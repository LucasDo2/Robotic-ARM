# Main assemblies and CAD handoff

## Original design — historical source links

These links are the owner's original design workspaces and may require authorized Onshape access. They are not the verified updated design.

- [Original B1 Robotic ARM](https://cad.onshape.com/documents/60e6859718664aa3485f638b/w/4dbe956d3237baf7438a4cc8/e/01f9e1ce06f69b4adf0fb255)
- [Original gripper assembly](https://cad.onshape.com/documents/a86cb5fa9f9a914cba4be07b/w/6f21affb75483d590b3ad79b/e/36931e7c5ed8db217d768056)
- [Original cycloidal design](https://cad.onshape.com/documents/f209675af4e9246ad40b8160/w/efae7330470eb2f960439c08/e/42ecedd95cf39eb01e18f137)

## Updated assembly — pending verified transfer

| Deliverable | Status |
|---|---|
| Named, version-specific updated Onshape assembly | Pending local integration and Onshape import/verification |
| Portable updated CAD archive from that exact Onshape version | Pending official export and independent reimport |
| Export manifest (format, units, source version, assembly and part counts, SHA-256, test scope) | Pending actual export bytes; no placeholders represented as results |

The original design remains preserved. The intended delivery sequence is locally verified high-fidelity CAD → updated Onshape assembly → official export from a named verified version → portable GitHub download. Successful upload alone is not proof of translated geometry. A neutral STEP import provides editable solids but does not reproduce the original parametric feature tree ([Onshape import guidance](https://cad.onshape.com/help/Content/Document/importing_files.htm)). The neutral model is not verified physical hardware. The original native Onshape source links are separate from the portable export; restricted-access links will be labeled as such. No sharing change is implied.

## Historical downloadable source and integration evidence

- [Original baseline STEP archive](baseline/README.md)
- [Historical editable integration trial CAD and verification reports](integration/README.md)
- [Current local engineering journal and illustrations](../docs/JOURNAL.md)
- [Detailed digital checks and limitations](../docs/ENGINEERING_LOG.md)

The historical Trial80 raw local development STEP was 119,878,466 bytes, which exceeds the normal Git file limit of 100 MiB. This is not the final Onshape export. Measure the verified official export/archive before publication. If its actual file size is too large for normal Git, a tagged downloadable GitHub Release asset (each file under 2 GiB) with an in-repository manifest is the intended portable option ([GitHub file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github), [release asset limits](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)). Native KiCad, firmware, and documentation remain stored in Git. Publication and clean download/reimport must be verified before the updated CAD links are filled in.


### 1 January 2027 local neutral checkpoint (development evidence, not the final download)

Trial109 is the independently reopened 977-occurrence local neutral mechanical/feedback CAD checkpoint, with 463 repeated exact new/replaced comparisons clear, valid named solids and twelve corrected disc two-way native Boolean witnesses. Its STEP is 123,525,657 bytes, SHA-256 `f621987321e8b636878b707a3ffe8834947690fc2f855de916c42a0897af48e2`. [Actual CAD preview](../docs/images/Arm_Integrated_Neutral_Trial109.jpg) and [engineering log](../docs/ENGINEERING_LOG.md). This is documented locally only; the verified updated Onshape-version export remains the intended portable CAD deliverable. Original source and historical archives remain unchanged. No final download or physical qualification is implied.

**Later local neutral checkpoint — Trial116:** Independently reopened 986 unique named valid solids, including the revised J5 crosslocked return and two conditional parent anchors. All 54 new/changed near-neighbor comparisons repeated clear. STEP 124,351,216 bytes; SHA-256 `9344bf8b6f1fa0e9cb3185be0bc96856cf594ebe6dbe8f0dded4822301d89ab3`. Trial109 image above remains the earlier documented view, not an image of Trial116. This checkpoint is offline only; the original Onshape assembly stays unchanged, and the eventual verified updated Onshape export must come from a separate copy. No production release.

**Base closure local checkpoint — Trial120 (development only):** the independent STEP export/reimport contains 1,028 unique valid single solids, incorporating the conditional replacement flange, six nominal #10-32 ×1/2-inch screw envelopes with 2 mm spacers, and narrower base disc/pin capture candidate. All 269 unique repeated near-pair comparisons and 24 separate fixture comparisons are clear; no unresolved pairs. STEP 125,033,537 bytes, SHA-256 `d9cec789ff5474080e539797d052611321bdaf157d9534217268df87fd3067f6`. This remains an offline neutral design, not final verified Onshape version or fabrication download. Original assembly remains untouched; future incorporation is only to a separate copy after offline verification.


![Actual Trial120 render](../docs/images/Arm_Integrated_Neutral_Trial120.jpg)

The offline assembly visualization is based on all 1,028 reopened occurrences. One visual face was not meshed; the underlying exact solid remained valid. Image SHA-256 `261631f60d8517119c7c3a5cc9c14a935feaa18dd6c29ec68ee3afe5610bc488`. [Stage-local motion and connector review](../docs/ENGINEERING_LOG.md) documents additional checks and limitations. These do not change the requirement for a separate Onshape copy and official verified export.


**Trial122 offline neutral J2 anchor checkpoint (development only):** Reopened 1,032 unique valid single-solid occurrences from 2,033,582 STEP entities, 125,098,010 bytes, SHA-256 `c52b973ceb77cb2cde20d1759c334c3d606fb51c9fa5833d2bb4a2e4f7763de2`. All 78 repeated changed near comparisons zero common volume, no inherited parent overlaps or unresolved. Max native bbox transfer delta 1.000003×10⁻⁷ mm, default integral difference 1.106×10⁻⁹ mm³. Two M6×12 nominal screw and washer envelope sets in a conditional separate parent clone, rephased with the downstream group. No thread-strength, movement, fabrication or original Onshape changes. Separate verified Onshape copy and official export remain pending.

**Cabinet Trial60 (development only):** actual new native board substrates, nominal rectangular mating proxies and replacement sleeve envelopes reopen as 735 valid solid occurrences, 203 repeated changed comparisons clear. Larger service reserve conflicts remain separately documented; [electrical/packaging rationale](../electronics/CONNECTOR_KEYING_REVISION.md) distinguishes nominal CAD fit from physical and service verification.


**Trial129 local J4 keeper checkpoint (development only):** 1,036 unique valid single-solid occurrences independently reopened; 57 changed near checks repeated clear. STEP 125,347,918 bytes and 2,037,993 entities, SHA-256 `7a77300c3db5f6c131b2cbb1b75ee49ae5fb1c12d9ab63d94b5a0593975f8881`. Separate reinforced saddle clones, keyed removable keeper lips and nominal M2.5×5 major envelopes. [Rationale and digital limits](../docs/ENGINEERING_LOG.md). This is documented offline only, not an approved manufacturing file or final Onshape export. Original assembly unchanged; incorporation is deferred and must use a separate copy.


**Trial141 local integrated J3 and wrist checkpoint (development only):** Independent native STEP reopening verifies 1,040 named valid single solids, 2,130,735 entities, 131,131,460 bytes, SHA-256 `ee55545e73bb842fef5946030a97a25d969e27e4f44f0208e98d6f531a8bae90`. 84 changed comparisons repeated: 82 clear; 2 inherited belt-envelope intersections unchanged to numerical tolerance with separately verified zero added-material overlap. Max bbox transfer delta 1.000003×10⁻⁷ mm and default integral delta 1.382×10⁻⁷ mm³. Includes detachable keyed J3 forks, reinforced collar clones, modeled major-screw envelopes, and wrist pulley dogs/low interrupted shoulder. [Engineering verification and limits](../docs/ENGINEERING_LOG.md). This is a local digital checkpoint; the official updated Onshape CAD is intentionally not incorporated/exported yet. The owner has requested a separate copy when incorporation is approved. Not a complete physical qualification or manufacturing release.


**Trial148 integrated offline wrist thrust checkpoint (development review):** Independently reopened 1,042 unique named valid single solids, 2,144,355 STEP entities, 132,095,146 bytes, SHA-256 `13f0d6fa417a505f78569707b1caa783398880671dc68540bb419a61e08148e6`. All 37 targeted exact near comparisons clear before and after STEP transfer (74 checks); all prior 84 comparisons repeated, 82 clear and two unchanged inherited belt-envelope intersections. The exact set difference found zero lost current-parent solids before and after reopening. Maximum bbox transfer change 1.000002×10⁻⁷ mm and default volume-integral change 1.877×10⁻⁷ mm³. The two separate keyed thrust liners and keeper additions preserve existing J5 anchor pockets. [Actual CAD preview](../docs/images/Arm_Integrated_Neutral_Trial148.jpg) · [tested scope and release limitations](../docs/DIGITAL_HANDOFF_CHECKLIST.md). This is the latest offline development review checkpoint, not an official export from the owner's Onshape workspace. The original Skeleton remains unchanged, and final transfer is deferred until a separate copy is approved. Full coupled motion, actual load/strength, endplay, liner axial capture, assembly sequence and physical tests remain open.
