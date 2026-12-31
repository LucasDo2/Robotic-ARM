# B1 visible arm | Mechanical audit

**Hold hardware quantities for release.** The counts in BOM.csv describe exported occurrences. They include repeated instances and do not establish stock on hand, missing quantities or an order list. No CAD or repository edits, no orders.

## Count reconciliation

| Immediate parent | Direct leaves | Solids | Invalid leaves |
|---|---:|---:|---:|
| Robotic ARM |118|203|2|
| NEMA 24 V2 10:1 Assembly |147|171|2|
| Assembly 1 (roller group) |25|63|1|
| NEMA 17 100:1 |104|104|2|
| Total |394|541|7|

The root's 121 children include three assemblies. Of 394 leaves, 389 have one solid each. Leaves 261, 287 and 394 (XDE suffixes 87, 92, 94) add 25, 39 and 88 solids. All three compounds fail the baseline validity check. The other failures are Part 5 at 16, 207, 372 and 380. The 92T bevel labels at 69 and 91 have bounds but no solids. Check native sections and export before trusting contact or mass. An import failure alone does not establish a design flaw.

**61 named bearings** comprise 11 flanged 35 mm ID, 13 rounded half-inch hex with 1.125 in OD, 9 rounded half-inch hex with 1 in OD, 10 round 0.375 in ID and 18 hex 3/8 in bore. The nine 1 in OD labels say 0.313 in wide (7.950 mm), yet their local thickness is 7.144 mm. Check the part drawing and flange recess before shimming. Maximum OD in the CSV includes flange geometry.

**Additional bearing-like sets** appear as 152 CirPattern balls plus 8 Revolve3 balls (5.625 mm), 16 race-like bodies and 24 thin ring-like bodies. This is consistent with eight 25-body bearings, each with 20 balls and a 65 × 7 mm outer envelope. Locate via leaves 24, 76, 129, 132, 145, 175, 302, 344. Confirm bore and native grouping before adding any to the 61. The 92 generic Part leaves include 44 probable Ø6 × 12 pins (339.3 mm³ each) and eight thin ring candidates (Parts 9 and 21, 12.075 × 1 mm envelope). Do not count these as bolts or ordinary washers.

**Four named pulleys** comprise two 15T and two 18T, all HTD 5 mm, 9 mm belt width, half-inch hex. Four Round Bore labels have two different envelopes and no confirmed tooth count. Two 18T spur gears and two 56T spur gears are separate. No explicit shaft, MaxSpline, nut, washer, insert, collar, clip, belt or spring labels establish quantities. A bore description identifies the mating profile only.

The [original README](https://github.com/LucasDo2/Robotic-ARM/blob/main/README.md) describes MaxSpline and hex drives, inserts, spring-loaded rollers and an N20, with BOM quantities TBD. Its NEMA 23 shoulder description differs from the NEMA 24 assembly label. Five Nema 17 (37) leaves are visible. Verify the actual motor drawings and assembly revision before selecting screws. README blob reviewed at 9a0043f4025884de321c7d8066eb86d36aef1b84.

## Prioritized checks | world coordinates in mm

### P0 — Resolve overlaps before release

* At X −168.117, Z 327.212, bodies 394.48 and 394.84 share a Ø4.953 bore axis and essentially identical 14.021 × 14.291 transverse envelopes. Their Y intervals 2.846–87.936 and 10.727–119.425 overlap by 77.209. Compare active configurations, section both, then check solid interference before counting either as separate stock. The same axis carries bearing pairs 7/113 and 6/80. Each pair has 5.08 center spacing against 7 width, giving 1.92 axial overlap. Confirm suppression and flange seats. No subtraction from occurrence totals.
* Two 18T half-inch hex pulleys 264/265 sit near roller-group shaft candidates 287.10/.16. Confirm adapters and drive profile against the 3/8 hex bearings. Check bore fit and torque transfer before retaining the ends.

### P1 — Close load paths

* The only 15 named screws are in the NEMA 24 group. Nine #10-32 × 1¾ in (44.45 under head) sit on a Ø73 circle about X 0, Z 114.3. Six #10-32 × 1¼ in (31.75) sit on Ø40.5. Head envelope Ø7.925, modeled overall lengths 49.276 and 36.576. Check insert or tapped termination, head clearance and locking. Body 261.20 has 11 Ø4.953 passages but 261.07 has nine matching outer passages. The omitted X/Z sites (−19.733,145.006) and (33.202,129.463) are near the separate four Ø5.3 × 20.9 motor holes. Do not fill the two sites by symmetry. Measure the actual motor threads and access.
* Base around Z at X/Y 0/0 has 11 matching Ø73 pattern stations through 394.74/.19/.35/.36 from Z 25.400 to 78.889. That 53.489 envelope includes an 8.89 long Ø6.1 section in .19. Body .44 has six Ø4.953 × 6.35 holes on Ø40.5 at Z 78.889–85.239. Section both patterns for counterbores, inserts, head side and usable grip. Do not copy shoulder screw lengths.
* Y-axis stacks at X/Z 94.502/294.188 and 18.249/372.454 need independent checks. At the first, 394.56 has eleven Ø7.93 recesses and eleven Ø4.953 passages, with eleven-hole layers 372, 380 and 320 nearby. Check six stepped sites at 394.75 (Ø7.93 × 4.83 and Ø4.953 × 1.52). At the second, 394.17 has nine Ø4.953 × 15.24 passages while 112 has eleven Ø4.953 × 16.54. Trace each continuous path and check head seating. A Ø7.93 recess against a Ø7.925 head leaves only ~0.005 diametral allowance if paired. Verify tolerances and tool access.
* MotorMounts.csv maps five 31 mm square patterns with four Ø2.5 × 7.474 motor bores each. Coaxial Ø3 matches are 4/4 at 14, 15 and 305 and 3/4 at 104 and 289. Inspect 394.24 at (−88.617,93.016,389.725) and (−100.114,93.291,402.070) for shared relief or omitted holes. Check M3 as a candidate only. Confirm tap depth, 3.81 or 4 plate thickness, 0–0.275 bore-end offsets and socket access. Bore span is not engagement.

### P2 — Retention and service

* ShaftCandidates.csv lists 22 selected bored bodies, 11 in each of 287 and 394. Two stepped bores have two rows each. These are inspection targets, including possible sleeves and competing versions. Check across flats, shoulders, end taps or through-bolts and groove dimensions. Inspect larger possible spline members 394.12/.53/.72 with axial spans 104.14/104.775/116.84 separately. Confirm native tooth form before specifying MaxSpline.
* Inspect spacer-like 394.08/.09/.39/.41/.63/.73 (19.05 × 1.27), .23 (19.05 × 2.54) and roller rings 287.07/.12/.20/.24/.28/.39 before adding thrust washers. Check endplay at wheels 269/270/278/280, shafts 287.04/.25 and bearing inner races. Select collars, clips or end washers only after checking available end length, running clearance and retention features. Confirm spring anchors and N20 bracket in native gripper. Inspect 9-wide belt-like bodies 394.78/.82 for pitch, routing and tension. Verify base anchoring separately against the support surface.

## Reproduction and limits

B1 Original Visible STEP SHA256 2533992E33A88A879A154FC3070895D093C2B871364F7CD6668130B5438B5036. XDE inventory SHA256 30C6342442FCA2A9B712511E119A24A87811BEAEB445BD7FB4159E7615EA5639. Leaf numbers are one-based JSON order. Body IDs append the two-digit OCP solid traversal index. Import IDs as text to preserve trailing zeros. Fresh read-only STEP traversal matched every leaf solid count and single-solid bounds within 0.001 mm. No equal full world boxes at 0.001 rounding across leaves or across bodies. This test cannot rule out partial overlaps, hidden instances or alternate configurations.

Cylinders.csv lists reversed cylindrical faces Ø1–16 with arc ≥3.13 radians. Split faces, recesses and fillets can create multiple rows or omissions. Motor matching compares transverse centers within 0.02 mm. Bounds and cylinder spans are geometric screening evidence only. No Boolean interference test, thread identification, physical fit, torque or load validation was performed. For each joint measure seated grip including washers, required engagement and bottom clearance before selecting length. Verify nut access, insert material and pullout, full motion and locking method.

## Updated procurement cross-reference

[Mechanical procurement candidates](BOM_Procurement_Candidates.csv) retains all counted bearings and gross replacement values, adds measured shaft spans and calculated four belt candidates, and identifies planning quantities. Owner-held bearings and shafts have separate estimated cash credits but are not removed from gross BOM cost.
