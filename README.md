# Robotic ARM

I am designing and building a six-degree-of-freedom robotic arm from scratch. The goal is to create a strong, modular, and mostly 3D-printable arm while learning how to design every major mechanical system myself, including the gearboxes, rotating joints, arm links, wrist, and gripper.

## How It Works

The arm uses several motors and custom reduction systems (Independently-Designed Cycloidal Drive) to create enough torque to move each joint accurately. Instead of designing a completely different gearbox for every joint, I created a modular 10:1 cycloidal gearbox that can be stacked or combined with belts and gears to reach the reduction needed for each part of the arm.

The rotating base uses a NEMA 17 motor with an approximately 20:1 reduction. The first main link uses a NEMA 23 motor with a 100:1 reduction because it needs to support and move most of the arm’s weight. The second link uses an approximately 80:1 reduction, while the wrist uses two independent transmission paths so its bevel gears can rotate separately.

For the gripper, I decided not to make a normal rigid claw. My design uses spring-loaded links and compliant rollers. The springs keep the gripper closed around an object, while an N20 gearmotor spins the rollers and pulls the object inward. This should let the gripper adjust around objects of different shapes and sizes without needing the motor to provide all of the gripping force.

## Design Approach

I wanted the arm to be configurable and use hardware I already have experience with through my school robotics team. The design uses parts such as REV MaxSpline, hex shafts, bearings, pulleys, belts, heat-set inserts, and custom 3D-printed components.

Weight is especially important because every joint has to support everything above it. I added lightening patterns to the links, gearboxes, and bevel gears while keeping material around the bearings, shafts, motors, and other high-stress areas. This has helped make the arm much lighter without removing the support needed for the mechanical parts.

## Current Progress

The main gearbox system, rotating base, first link, second link, third link, independent wrist transmission, bevel-gear system, and gripper have all been designed in CAD. I have also been checking clearances, correcting collisions, adding the real hardware into the assemblies, and updating the mass estimates so the motor and torque calculations are more accurate.

The project is still in progress. My next steps are finishing the remaining motor mounts and fasteners, preparing the parts for manufacturing, assembling the physical arm, adding the electronics, and writing the control software.

## Bill of Materials

Prices and quantities will be updated as the physical build progresses.

| Part | Quantity | Estimated Unit Price | Estimated Total | Link |
|---|---:|---:|---:|---|
| NEMA 23 stepper motor | TBD | $TBD | $TBD | Add purchase link |
| NEMA 17 stepper motor | TBD | $TBD | $TBD | Add purchase link |
| N20 geared motor | TBD | $TBD | $TBD | Add purchase link |
| REV MaxSpline shaft | TBD | $TBD | $TBD | Add purchase link |
| Hex shaft | TBD | $TBD | $TBD | Add purchase link |
| Bearings | TBD | $TBD | $TBD | Add purchase link |
| Timing belts and pulleys | TBD | $TBD | $TBD | Add purchase link |
| Compliant rollers | TBD | $TBD | $TBD | Add purchase link |
| Springs | TBD | $TBD | $TBD | Add purchase link |
| Heat-set inserts and fasteners | TBD | $TBD | $TBD | Add purchase link |
| 3D-printing filament | TBD | $TBD | $TBD | Add purchase link |
| **Total** |  |  | **$TBD** |  |

## CAD Files

The editable CAD and exported design files are available in the [CAD folder](./CAD).

The complete Onshape document can be viewed here: [Open the editable CAD](https://cad.onshape.com/documents/60e6859718664aa3485f638b/w/4dbe956d3237baf7438a4cc8/e/01f9e1ce06f69b4adf0fb255).

## Project Journal

My complete build journal, progress pictures, design changes, and recorded hours are available on my [Hack Club Forge project](https://forge.hackclub.com/projects/1393).
