"""Record delivery size once per successful EIDOS execution."""
from .baseline import METHOD, TEMPLATE_SHA256, render
from .database import analytics_connection
from ..history import now
from ..planner import digest


def record_delivery(root, directory, manifest, package, raw):
    if manifest["state"] != "APPLIED" or manifest["package_sha256"] != digest(raw):
        raise ValueError("Delivery measurement requires a matching applied run.")
    with analytics_connection(root) as (_, connection):
        stored = connection.execute(
            "SELECT baseline_bytes, package_bytes FROM delivery_metrics WHERE run_id=? AND method=?",
            (manifest["run_id"], METHOD),
        ).fetchone()
        if stored is not None:
            return False, stored["baseline_bytes"], stored["package_bytes"]
        baseline = len(render(directory, package))
        packed = len(raw)
        connection.execute(
            """INSERT INTO delivery_metrics (
                run_id, method, update_id, repository_id, package_sha256,
                applied_at, recorded_at, category, engine_version,
                baseline_template_sha256, baseline_bytes, package_bytes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                manifest["run_id"], METHOD, package["id"], manifest["repository_id"],
                manifest["package_sha256"], manifest.get("applied_at", manifest["updated_at"]),
                now(), package["category"], manifest["engine_version"], TEMPLATE_SHA256, baseline, packed,
            ),
        )
    return True, baseline, packed
