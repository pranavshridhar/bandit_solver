from abc import ABC, abstractmethod
from io import StringIO
from pathlib import Path

from paramiko import RSAKey


# TODO:
# - Always a cleaner way to implement this.
# - Writing docstring is a good habit
# - Fun problem: try to NOT write to disk.

class AuthenticationMethod(ABC):
    """
    An AuthenticationMethod is how we authenticate into the bandit server from a user.
    Kept as an abstrct class because it can be Password or PrivateKey, and best if we aren't 
    constantly trying to tell the difference in the Solver.
    """
    
    def __init__(self, level: int):
        self._level = level

    @property
    @abstractmethod
    def paramiko_kwargs(self) -> dict:
        """
        Returns the `paramiko.SSHClient.connect` kwargs for this authentication method.
        """
        raise NotImplementedError

    @property
    @abstractmethod
    def suggested_filename(self) -> str:
        """
        Returns the suggested filename in which to store the authentication method.
        """
        raise NotImplementedError

    @property
    @abstractmethod
    def raw(self) -> str:
        """
        Returns the canonical string representation of the authentication method.
        """
        raise NotImplementedError


class Password(AuthenticationMethod):
    # TODO: Give a better docstring
    """
    Password is an authentication method that will hold a literal string.
    This needs to be passed as a string, so this is easy.
    """

    def __init__(self, level: int, password_text: str):
        super().__init__(level)
        self._password_text = password_text.strip()

    @property
    def paramiko_kwargs(self) -> dict:
        """
        Returns the `paramiko.SSHClient.connect` kwarg: `password`
        """
        return {"password": self._password_text}

    @property
    def suggested_filename(self) -> str:
        fpath = Path(f'./auths') / 'passwords' / f'bandit{self._level}.txt'
        return str(fpath.resolve())

    @property
    def raw(self) -> str:
        return self._password_text


class PrivateKey(AuthenticationMethod):
    """
    PrivateKey is an authentication method that will hold more information about the private key
    than Password does about a password.
    Paramiko really prefers that we source the private key as an actual file, so that's exactly why we abstract kwargs method.
    """
    # TODO: Add docstring to explain this
    # TODO: Account for possibility of not storing private key as file for the purpose of blazing through all levels

    def __init__(self, level, raw_key: str):
        super().__init__(level)
        self._raw_key = raw_key

    @property
    def suggested_filename(self) -> str:
        fpath = Path(f'./auths') / 'private_keys' / f'bandit{self._level}_key.private'
        return str(fpath.resolve())

    def _key_from_raw(self) -> RSAKey:
        with StringIO(self._raw_key) as key_stream:
            return RSAKey.from_private_key(key_stream)

    @property
    def paramiko_kwargs(self) -> dict:
        """
        Returns the `paramiko.SSHClient.connect` kwarg: `pkey`
        """
        return {"pkey": self._key_from_raw()}

    @property
    def raw(self) -> str:
        return self._raw_key

