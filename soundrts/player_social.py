"""Identity and social lists for the online player list.

There is no account system, so a login alone is only a display name that
anyone can retype.  Two cheap mechanisms make the private chat a bit
safer without a password database:

* a **friend code**: a short code derived from stable local settings
  (mods, sound packs, language, login).  It is not a secret and it is not
  a password, but it is not inside the login either, so retyping
  somebody's name does not reproduce their code;
* **friends and blocked lists**, owned by a login (or by a friend code
  when the player connects from another machine).

The players list shows the result of the check ("verified by friend
code", "name only"), so the player can decide whether to trust a chat.

Everything is stored in one small JSON document next to the player
records::

    {
      "friends": {"zhangsan": ["lisi", "ABC123"]},
      "blocked": {"zhangsan": ["wangwu"]}
    }
"""

from __future__ import annotations

import hashlib
import json
import os
from typing import Dict, List, Optional, Tuple

from .lib.log import warning
from .paths import CONFIG_DIR_PATH

SOCIAL_FILENAME = "server_social.json"
FRIEND_CODE_LENGTH = 6
MAX_ENTRIES_PER_LIST = 200


def friend_code_for(res=None, login: str = "") -> str:
    """Short code identifying one installation (not a password)."""
    parts = []
    try:
        if res is not None:
            parts += [str(getattr(res, "mods", "") or ""), str(getattr(res, "soundpacks", "") or "")]
            lang = getattr(res, "language", None)
            if lang:
                parts.append(str(lang))
    except Exception:
        pass
    parts.append(str(login or ""))
    digest = hashlib.md5("\x1f".join(parts).encode("utf-8", "replace")).hexdigest()
    return digest[:FRIEND_CODE_LENGTH].upper()


def normalize_code(code: str) -> str:
    return "".join(c for c in str(code or "") if c.isalnum())[:FRIEND_CODE_LENGTH].upper()


def _clean_entries(entries) -> List[str]:
    result = []
    for entry in entries or []:
        entry = str(entry).strip()
        if entry and entry not in result:
            result.append(entry[:20])
    return result[-MAX_ENTRIES_PER_LIST:]


class SocialLists:
    """Friends and blocked lists, saved in a JSON document."""

    def __init__(self, directory: Optional[str] = None):
        self.directory = directory
        self._data: Optional[Dict[str, Dict[str, List[str]]]] = None

    @property
    def path(self) -> str:
        return os.path.join(self.directory or CONFIG_DIR_PATH, SOCIAL_FILENAME)

    def _load(self) -> Dict[str, Dict[str, List[str]]]:
        if self._data is not None:
            return self._data
        data: Dict[str, Dict[str, List[str]]] = {
            "friends": {},
            "blocked": {},
            "requests": {},
        }
        try:
            with open(self.path, encoding="utf-8") as f:
                raw = json.load(f)
        except FileNotFoundError:
            raw = {}
        except (OSError, json.JSONDecodeError):
            warning("couldn't read social lists: %s", self.path)
            raw = {}
        if isinstance(raw, dict):
            for kind in ("friends", "blocked", "requests"):
                section = raw.get(kind)
                if isinstance(section, dict):
                    for owner, entries in section.items():
                        data[kind][str(owner)] = _clean_entries(entries)
        self._data = data
        return data

    def _save(self) -> None:
        data = self._load()
        try:
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)
                f.write("\n")
            os.replace(tmp, self.path)
        except OSError:
            warning("couldn't write social lists: %s", self.path)

    def friends(self, owner: str) -> List[str]:
        return list(self._load()["friends"].get(owner, []))

    def blocked(self, owner: str) -> List[str]:
        return list(self._load()["blocked"].get(owner, []))

    def is_blocked(self, owner: str, other: str) -> bool:
        return other in self.blocked(owner)

    def _toggle(self, kind: str, owner: str, entry: str) -> bool:
        """Add ``entry`` if absent, remove it if present; return the new state."""
        entry = str(entry).strip()
        if not owner or not entry:
            return False
        data = self._load()
        section = data[kind]
        entries = _clean_entries(section.get(owner))
        if entry in entries:
            entries.remove(entry)
            present = False
        else:
            entries.append(entry)
            present = True
        section[owner] = entries
        self._save()
        return present

    def toggle_friend(self, owner: str, entry: str) -> bool:
        return self._toggle("friends", owner, entry)

    def add_friend(self, owner: str, entry: str) -> bool:
        """Add ``entry`` to ``owner``'s friends (no consent step).

        There is no account system, so a two-way request/accept dance gave
        no real guarantee anyway: the list is a convenience, and the other
        player keeps the final word through the blocked list.  Returns
        False when they were already friends.
        """
        data = self._load()
        entries = _clean_entries(data["friends"].get(owner))
        if entry in entries:
            return False
        entries.append(entry)
        data["friends"][owner] = entries
        self._save()
        return True

    def toggle_blocked(self, owner: str, entry: str) -> bool:
        return self._toggle("blocked", owner, entry)

    def remove_friend(self, owner: str, entry: str) -> None:
        data = self._load()
        entries = _clean_entries(data["friends"].get(owner))
        if entry in entries:
            entries.remove(entry)
            data["friends"][owner] = entries
            self._save()

    # -- requests saved by older servers -----------------------------------
    #
    # Adding a friend used to need the other player's consent (a request was
    # kept apart from the friends list until they accepted it).  On a server
    # with no accounts a display name proves nothing, so the dance gave no
    # real guarantee: a friend is now simply added, and the other player
    # keeps the final word through the blocked list.  The "requests" section
    # of the JSON file is still read, so a pending request saved by an
    # older server is not lost -- it is only shown, and it can no longer be
    # accepted or refused.

    def requests_from(self, owner: str) -> List[str]:
        """Requests ``owner`` sent, saved by an older server (read only)."""
        return list(self._load()["requests"].get(owner, []))

    def requests_to(self, login: str) -> List[str]:
        """Requests sent to ``login``, saved by an older server (read only)."""
        data = self._load()["requests"]
        return [owner for owner, entries in data.items() if login in entries]


def identify(
    login: str,
    claimed_code: str = "",
    records=None,
    social: Optional[SocialLists] = None,
) -> Tuple[str, str]:
    """Canonical login and how sure we are about it.

    Returns ``(canonical_login, status)`` where status is one of:

    * ``"code"`` -- the claimed code is the one the server remembers for
      this name (a friend code match);
    * ``"friend"`` -- the code belongs to another name, and this name is in
      that name's friends list;
    * ``"name"`` -- only the display name is known (nothing verified).

    The login is never rewritten: a name is shown as typed, with the
    status beside it, so that a player is never silently renamed to
    somebody else.
    """
    code = normalize_code(claimed_code)
    if records is not None and code:
        known = records.login_of_friend_code(code)
        if known == login:
            return login, "code"
        if known and social is not None and login in social.friends(known):
            return login, "friend"
    return login, "name"
