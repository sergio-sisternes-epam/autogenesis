from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import dependency_contract


class DependencyContractTests(unittest.TestCase):
    def test_repository_manifest_and_lock_are_exact(self) -> None:
        self.assertEqual(dependency_contract.validate_manifest(), [])
        self.assertEqual(dependency_contract.validate_lock(), [])

    def test_atlas_manifest_version_pin_is_required_and_exact(self) -> None:
        manifest = (dependency_contract.ROOT / "apm.yml").read_text(
            encoding="utf-8"
        )
        expected = (
            "    - name: atlas\n"
            "      marketplace: atlas\n"
            "      version: b012e92ef10aaaee451e99253ea2968066521ec7\n"
        )
        self.assertIn(expected, manifest)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "apm.yml"
            path.write_text(
                manifest.replace(
                    expected,
                    expected.replace(
                        "b012e92ef10aaaee451e99253ea2968066521ec7",
                        "768032b7c60cd1dc9329559e5307dc60d2b892d1",
                    ),
                ),
                encoding="utf-8",
            )
            self.assertTrue(dependency_contract.validate_manifest(root))
            path.write_text(
                manifest.replace(
                    "      version: b012e92ef10aaaee451e99253ea2968066521ec7\n",
                    "",
                ),
                encoding="utf-8",
            )
            self.assertTrue(dependency_contract.validate_manifest(root))

    def test_all_direct_refs_are_released_tags(self) -> None:
        for dependency in dependency_contract.EXPECTED_DEPENDENCIES:
            self.assertEqual(
                dependency.source,
                f"{dependency.name}@{dependency_contract.MARKETPLACE}",
            )
            self.assertRegex(dependency.version, r"^[0-9]+\.[0-9]+\.[0-9]+$")
            self.assertRegex(dependency.commit, r"^[0-9a-f]{40}$")
            self.assertRegex(dependency.ref, r"^v[0-9]+\.[0-9]+\.[0-9]+$")

    def test_lock_commit_drift_is_rejected(self) -> None:
        content = (dependency_contract.ROOT / "apm.lock.yaml").read_text(
            encoding="utf-8"
        )
        content = content.replace(
            dependency_contract.EXPECTED_DEPENDENCIES[0].commit,
            "0" * 40,
            1,
        )
        errors = dependency_contract.validate_lock_text(content)
        self.assertTrue(any("atlas.resolved_commit" in error for error in errors))

    def test_consumer_dependency_refs_require_pinned_full_commits(self) -> None:
        content = (dependency_contract.ROOT / "apm.lock.yaml").read_text(
            encoding="utf-8"
        )
        for dependency in dependency_contract.EXPECTED_DEPENDENCIES:
            content = content.replace(
                f"resolved_ref: {dependency.ref}\n",
                f"resolved_ref: {dependency.commit}\n",
            )
        self.assertEqual(dependency_contract.validate_lock_text(content), [])
        self.assertEqual(dependency_contract.validate_lock_text(content, exact=False), [])
        dependency = dependency_contract.EXPECTED_DEPENDENCIES[0]
        for value in (dependency.ref, "0" * 40, dependency.commit[:12]):
            with self.subTest(resolved_ref=value):
                modified = content.replace(
                    f"resolved_ref: {dependency.commit}",
                    f"resolved_ref: {value}",
                )
                errors = dependency_contract.validate_lock_text(modified, exact=False)
                self.assertTrue(any("atlas.resolved_ref" in error for error in errors))
        modified = content.replace(
            f"resolved_commit: {dependency.commit}", f"resolved_commit: {'0' * 40}"
        )
        self.assertTrue(
            any("atlas.resolved_commit" in error for error in dependency_contract.validate_lock_text(modified))
        )

    def test_root_lock_accepts_only_expected_tag_or_pinned_sha(self) -> None:
        original = (dependency_contract.ROOT / "apm.lock.yaml").read_bytes()
        self.assertTrue(
            any(
                "resolved_ref" in error
                for error in dependency_contract.validate_lock_text(
                    original.decode("utf-8")
                )
            )
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            lock = root / "apm.lock.yaml"
            lock.write_bytes(original)
            self.assertEqual(dependency_contract.validate_lock(root), [])
            lock.write_bytes(original + b"\n")
            self.assertTrue(
                any(
                    "resolved_ref" in error
                    for error in dependency_contract.validate_lock(root)
                )
            )
        dependency = dependency_contract.EXPECTED_DEPENDENCIES[0]
        for ref in ("v9.9.9", dependency.commit[:12], "0" * 40, ""):
            with self.subTest(resolved_ref=ref):
                modified = original.decode("utf-8").replace(
                    f"resolved_ref: {dependency.ref}",
                    f"resolved_ref: {ref}",
                )
                self.assertTrue(
                    any("atlas.resolved_ref" in error for error in dependency_contract.validate_lock_text(modified))
                )

    def test_known_anchor_warnings_are_exact_and_documented(self) -> None:
        self.assertEqual(dependency_contract.KNOWN_ANCHOR_DIVERGENCES, ())
        contributing = (dependency_contract.ROOT / "CONTRIBUTING.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("b012e92ef10aaaee451e99253ea2968066521ec7", contributing)
        self.assertIn("480fc5fc9f0b1c280cd2301dccbf76ff63ddbc4e", contributing)
        self.assertNotIn("9088a99a613d9ccc53ec2a15341714139291633f", contributing)
        self.assertNotIn("expected and reviewed, not suppressed", contributing)

    def test_direct_okf_usage_requires_new_module_skill_paths(self) -> None:
        self.assertEqual(
            dependency_contract.validate_direct_okf_usage(
                dependency_contract.ROOT
            ),
            [],
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative_path in dependency_contract.DIRECT_OKF_CALLERS:
                path = root / relative_path
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(
                    "Load skill named `okf` before continuing.\n",
                    encoding="utf-8",
                )
            self.assertEqual(dependency_contract.validate_direct_okf_usage(root), [])

    def test_old_direct_okf_paths_no_longer_satisfy_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            legacy = root / "references/modules/workflow-discipline.md"
            legacy.parent.mkdir(parents=True, exist_ok=True)
            legacy.write_text("skill named `okf`\n", encoding="utf-8")

            errors = dependency_contract.validate_direct_okf_usage(root)

            self.assertTrue(
                any("references/modules/workflow-discipline/SKILL.md" in error for error in errors)
            )
            self.assertTrue(
                any(
                    "references/modules/validate-okf-conformance/SKILL.md" in error
                    for error in errors
                )
            )


if __name__ == "__main__":
    unittest.main()
