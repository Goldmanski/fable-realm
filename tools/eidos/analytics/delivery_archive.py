"""Read and reconstruct a historical delivery pair without executing either file."""
from dataclasses import dataclass

from .baseline import METHOD, TEMPLATE_SHA256, render
from ..history import local_storage, previous_runs, repository_key
from ..package import parse_package, read_package_bytes
from ..planner import digest
from ..repository import filesystem_path, inspect


@dataclass(frozen=True)
class Delivery:
    run_id: str
    update_id: str
    package_sha256: str
    baseline_sha256: str
    baseline_bytes: int
    package_bytes: int
    baseline_tokens: int | None
    package_tokens: int | None
    tokenizer: str | None

    @property
    def archive_identity(self):
        return (self.run_id, self.update_id, self.package_sha256, self.baseline_sha256,
                self.baseline_bytes, self.package_bytes)

    @property
    def estimate(self):
        return self.baseline_tokens, self.package_tokens, self.tokenizer


def delivery_records(connection, root):
    rows = connection.execute(
        """SELECT run_id, update_id, package_sha256, baseline_template_sha256,
                  baseline_bytes, package_bytes, baseline_tokens, package_tokens, tokenizer
           FROM delivery_metrics WHERE repository_id=? AND method=? ORDER BY applied_at, run_id""",
        (repository_key(root), METHOD),
    )
    return [Delivery(*row) for row in rows]


class DeliveryArchives:
    def __init__(self, root):
        self.storage = local_storage(root)
        key = repository_key(root)
        self.journals = {path.name: (path, data) for path, data in previous_runs(self.storage, key)
                         if data.get("repository_root") == str(root)}

    def read_pair(self, row):
        journal = self.journals.get(row.run_id)
        if journal is None or row.baseline_sha256 != TEMPLATE_SHA256:
            raise ValueError("Missing journal or unsupported baseline.")
        directory, manifest = journal
        package_directory = filesystem_path(self.storage / "update-packages" / row.run_id)
        if inspect(package_directory.parent) is None or inspect(package_directory) is None:
            raise ValueError("Missing package archive.")
        path = package_directory / "package.eidos.json"
        if inspect(path) is None:
            raise ValueError("Missing package archive.")
        package, _ = read_package_bytes(path)
        if (len(package) != row.package_bytes or digest(package) != row.package_sha256
                or manifest.get("package_sha256") != row.package_sha256):
            raise ValueError("Archived package differs from the delivery record.")
        script = render(directory, parse_package(package))
        if len(script) != row.baseline_bytes:
            raise ValueError("Reconstructed script differs from the delivery size.")
        return script, package
