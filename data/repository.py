"""Shared storage interfaces used by the domain services."""


class Files:
    def save(self, ident, content):
        """TODO · Persist an attachment within the current transaction."""
        raise NotImplementedError

    def get(self, ident):
        """TODO · Return attachment bytes for the requested ID."""
        raise NotImplementedError

    def delete(self, ident):
        """TODO · Remove the attachment within the current transaction."""
        raise NotImplementedError


class Repository:
    def transaction(self):
        """TODO · Provide a context manager yielding (state, files)."""
        raise NotImplementedError
