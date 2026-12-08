---
title: Pathfinder
category: AEC Software
summary: The principles and application of Pathfinder for occupant behavior, evacuation
  dynamics, and egress performance assessment.
article_type: Research
cover: /images/research/pathfinder/pathfinder-thumbnail-75ce0b582d.png
slug: pathfinder
date: '2026-12-05'
publish: true
---

Pathfinder is **agent-based movement simulation**. It represents each person as individual occupants in a space. Each occupant has **properties and instruction** such as walking speed, representative shape to calculate how much does a person occupy, behavior to identify where does this person go, movement restrictions, and mobility characteristic. 

The main objective of occupant evacuation simulation with Pathfinder is to determine the **Evacuation Time**, which represents the time required for occupants to reach their designated evacuation destinations. 

In the context of Fire Safety Engineering, the evacuation time obtained from Pathfinder can directly represent the **Required Safe Egress Time (RSET)**, as long as all the relevant time components, including detection time, notification time, pre-movement time, and movement time, are incorporated into the simulation.

### Simulation Modeling
This process need some data inputs to configure the simulation, including: 
#### Building Information
A building model is needed to represents the environment where people will move. The building data may be provided in the form of 2D architectural floor plans, 3D architectural models, BIM models, CAD models, or IFC models. 

##### Import Model 

{{< research-image src="/images/research/pathfinder/pasted-image-20261205205014-7ec1341cc6.png" alt="Pasted image 20261205205014" size="large" >}}

The Revit building model is exported to IFC format and imported into Pathfinder using `File → Import`. The imported building geometry is displayed in the 3D View and organized under **Imported Geometry**.

The assigned `Import Type` should be reviewed and corrected where necessary before generating the Navigation Geometry.

##### Creating Navigation Mesh
Pathfinder **does not use imported geometry** as the actual working surface. It uses something called a Navigation Mesh. The navigation geometry is organized into Rooms, Doors, Stairs, Ramps, and other circulation components. Navigation Geometry is generated from the imported IFC model using `Model → Generate Model from BIM`.

The generated Navigation Geometry must then be reviewed and corrected to ensure accurate occupant movement.

**Import Type Classification**

| Import Type    | Function                                                                        |
| -------------- | ------------------------------------------------------------------------------- |
| `<ignored>`    | Excludes objects from navigation geometry generation                            |
| Building       | Provides building-level information for supported BIM-based occupant generation |
| Door           | Generates connecting doors and exits                                            |
| Escalator      | Generates stair-like navigation geometry for escalators                         |
| Floor          | Identifies potential walkable surfaces                                          |
| Moving Walkway | Generates room geometry for moving walkways                                     |
| Obstruction    | Defines boundaries and removes obstructed walking areas                         |
| Ramp           | Generates room geometry from sloped surfaces                                    |
| Room           | Generates walkable room geometry                                                |
| Stair          | Generates stair navigation components                                           |

|
*Check the geometry generated automatically by pathfinder, usually there are broken geometry in some rooms, stairs, and ramps*

{{< research-image src="/images/research/pathfinder/pasted-image-20261205205225-42c39f64f7.png" alt="Pasted image 20261205205225" size="large" >}}

*Imported 3D building geometry with verified Import Type classifications.*

#### Occupant Information
##### Occupant Data (population input)
Occupant Data is needed to identify who is inside the building. These data should **come from the project information**, such as building occupancy data, expected users and visitors, room occupancy schedules, applicable occupant load calculation, and actual operational record where available. 

{{< research-image src="/images/research/pathfinder/pasted-image-20261126081147-e12448a3aa.png" alt="Pasted image 20261126081147" size="large" >}}

Occupant can be placed either individually or in groups, with specific profiles and behaviors assigned to each occupant.

##### Occupant Profiles (Physical Characteristics)

Occupant Profile is a set of parameters that defines the physical characteristics, movement capabilities, and movement preferences of a person during an evacuation simulation. Pathfinder have a feature to create profiles and assign them to multiple occupants. For example, different profiles for adults, children, elderly people, or patients with limited mobility can be created as profile libraries. 

Occupant Profile consists of 7 main components: 
{{< research-image src="/images/research/pathfinder/pasted-image-20261123162539-daf4be4af8.png" alt="Pasted image 20261123162539" size="large" >}}

| Component       | Definition                                         | Examples                                                             |
| --------------- | -------------------------------------------------- | -------------------------------------------------------------------- |
| Charcateristics | Physical characteristics and movement capabilities | walking speed, body size, movement priority                          |
| Movement        | How occupants interact with their surroundings     | Require assistance, initial orientation, escalator preference        |
| Restrictions    | Which building components an occupant can use      | Allowed doors, stairs, elevators, and ramps                          |
| Door Choice     | How occupants appear in the 3D simulation          | Travel time, waiting time, congestion                                |
| Animation       | How occupants appear in the 3D simulation          | Standing, walking, sitting, lying down                               |
| Output          | What detailed data is recorded                     | Individual speed and position over time                              |
| Advanced        | More detailed movement calculations                | Acceleration, collision avoidance, personal distance, speed in smoke |
*the occupants profiles are created based on Research Article: Human behaviour during a healthcare facility evacuation drills: Investigation of pre-evacuation and travel phases by Rahouti and friends. *
##### Occupant Behaviors (Instructions)

In Pathfinder, a **Behavior defines what an occupant does during a simulation**. It controls the sequence of actions that an occupant follows, such as waiting, moving to a specific location, assisting another occupant, or leaving the building through an exit. A Behavior consists of one or more **Actions** that are performed in a specific order. 

{{< research-image src="/images/research/pathfinder/pasted-image-20261126085808-599f39b5b8.png" alt="Pasted image 20261126085808" size="large" >}}

Pathfinder provides several Actions that can be combined to create different evacuation Behaviors.

| Action                 | Description                                                                        |
| ---------------------- | ---------------------------------------------------------------------------------- |
| Goto Exits             | Directs occupants toward an available or selected exit.                            |
| Goto Rooms             | Directs occupants to one or more selected rooms.                                   |
| Goto Waypoint          | Directs occupants to a specific location.                                          |
| Goto Refuge Rooms      | Directs occupants toward designated refuge areas.                                  |
| Wait                   | Makes occupants wait for a specified duration.                                     |
| Wait Until             | Makes occupants wait until a specified simulation time.                            |
| Assist Occupants       | Allows staff to assist occupants who require help.                                 |
| Wait for Assistance    | Makes occupants wait until the required assistance is available.                   |
| Detach from Assistants | Releases assisting staff from the occupant.                                        |
| Change Behavior        | Changes the occupant's current Behavior to another Behavior.                       |
| Change Profile         | Changes the occupant's physical or movement characteristics during the simulation. |

### Simulation Parameters

After defining the building geometry, occupant population, profiles, and behaviors, simulation parameters need to be configured to determine how Pathfinder calculates occupant movement and records the simulation results.

{{< research-image src="/images/research/pathfinder/pasted-image-20261205211214-e938f4bf96.png" alt="Pasted image 20261205211214" size="small" >}}

There are several simulation parameters that need to be considered, including:

**1. Time Parameters**

The **Time Limit** determines the maximum duration of the simulation, while the Time Step Size determines how frequently Pathfinder calculates occupant movement. The simulation duration should be sufficient for all occupants to complete their evacuation.

**2. Output Parameters**

Output Parameters determine how frequently the simulation results are recorded, including numerical data and spatial visualizations. These parameters affect the level of detail available for results analysis.

**3. Movement Simulation Mode**

Pathfinder provides two movement simulation modes with different approaches to calculating occupant movement:

- **Steering Mode:** Calculates individual occupant movement by considering interactions between occupants and their surroundings, including collision avoidance and congestion.
- **SFPE Mode:** Calculates occupant movement based on occupant density and flow rates through doors and exits.

Other simulation parameters can be kept at their default settings unless specific simulation requirements are identified.


##### Validate and Run
During the simulation, Pathfinder provides information such as simulation time, computation time, total occupants, and remaining occupants. A simulation should not be considered complete simply because the 3D animation stops. Users should verify that the simulation process has finished and review the number of occupants who have reached their destinations.

##### Reviewing Simulation Results
After the simulation finishes, Pathfinder generates visual and numerical outputs. These results can be used to evaluate evacuation performance.

| Output                     | Purpose                                                                      |
| -------------------------- | ---------------------------------------------------------------------------- |
| Evacuation Completion Time | Determines when occupants complete evacuation.                               |
| Occupant History           | Records individual occupant movement and status.                             |
| Door History               | Evaluates movement through doors and exits.                                  |
| Room History               | Shows occupant conditions and movement within rooms.                         |
| Congestion Analysis        | Identifies areas with high occupant concentration.                           |
| Measurement Regions        | Provides movement, density, and flow-related measurements in selected areas. |

### Evacuation Time Analysis

The main objective of occupant evacuation simulation with Pathfinder is to determine the evacuation time and evaluate evacuation performance within a building. 

During evacuation, occupants interact with each other while moving through the available circulation routes. An increase in occupant density may reduce movement speed, while limited circulation capacity may cause congestion and queuing, resulting in longer evacuation times.

Based on these principles, evacuation performance is evaluated through four main parameters: **occupant density, movement speed, door flow rate, and congestion**.

These parameters can be analyzed through numerical data, graphs, and spatial visualizations generated by Pathfinder.

##### Total Evacuation Time 
The total evacuation time represents the time required for all evaluated occupants to reach their designated evacuation destinations.

Evacuation progress can be evaluated through the Remaining Occupants vs Time and Exited Occupants vs Time graphs. 

{{< research-image src="/images/research/pathfinder/pasted-image-20261205215351-315db2491f.png" alt="Pasted image 20261205215351" size="large" >}}


The total evacuation time is determined when the last evaluated occupant reaches the designated evacuation destination. The number of successfully evacuated occupants should also be verified to ensure that evacuation has been completed.

| Analysis Parameter  | Unit        |
| ------------------- | ----------- |
| Total Occupants     | 347 persons |
| Evacuated Occupants | 347 persons |
| Remaining Occupants | 0 persons   |
| Minimum Exit Time   | 2 s         |
| Average Exit Time   | 145.5 s     |
| Maximum Exit Time   | 675.78 s    |

##### Occupant Density

Occupant density represents the number of occupants per unit area. An increase in occupant density may restrict individual movement due to limited available space and interactions between occupants.

The general relationship between occupant population and occupied area can be expressed as:

\[ \rho=\frac{N}{A} \]

Where:

- \(\rho\) = Occupant density (persons/m²)
- \(N\) = Number of occupants
- \(A\) = Area (m²)

In Pathfinder, occupant density can be evaluated using **Measurement Regions** and **Occupant Contours**. Measurement Regions provide density values over time within specified areas, while Occupant Contours visualize the spatial distribution of occupant density.

The analysis is used to identify areas with high occupant concentration, particularly along corridors, stairs, and areas approaching exit doors.

{{< research-media type="youtube" id="_22f_rDoUOk" title="">}}

Based on the Density visualization generated through Occupant Contours, Emergency Stair 1 is identified as one of the areas with relatively high occupant density, indicated by the red color. Therefore, further quantitative analysis is conducted using Measurement Regions to obtain Density vs Time and Level of Service (Stairway) vs Time graphs. 

{{< research-image src="/images/research/pathfinder/pasted-image-20261206171721-4c6ce1a878.png" alt="Pasted image 20261206171721" size="large" >}}{{< research-image src="/images/research/pathfinder/pasted-image-20261206171724-ff72fbd31b.png" alt="Pasted image 20261206171724" size="large" >}}

Based on the graphs, Emergency Stair 1 is predominantly used during the initial 170 seconds of the evacuation, followed by minor occupant activity between approximately 250 and 365 seconds. 

The occupant density increases rapidly during the initial stage of evacuation. During this period, the Level of Service decreases from A to C, indicating more restricted movement conditions due to occupant accumulation. 

These conditions indicate potential movement restrictions and congestion during the initial stage of evacuation.

##### Movement Speed
Movement speed represents the rate at which occupants move throughout the building. Actual movement speed may differ from the walking speed specified in occupant profiles, occupant interactions, and movement restrictions.

In Pathfinder, movement speed within specified areas can be evaluated using **Measurement Regions**, which provide velocity values (m/s) over time. Movement speed can also be visualized using **Speed Contours**.

Based on the case, the relevant measurement region to measure movement speed are in Emergency Stair and evacuation ramp. 

{{< research-image src="/images/research/pathfinder/pasted-image-20261206174328-d7dd6a9ac9.png" alt="Pasted image 20261206174328" size="large" >}}

{{< research-image src="/images/research/pathfinder/pasted-image-20261206174343-627f403eb0.png" alt="Pasted image 20261206174343" size="large" >}}

Movement speed is evaluated using Measurement Regions placed at Emergency Stair 1 and the evacuation ramp. 

The movement speed at Emergency Stair 1 starts at approximately 1m/s and gradually decreases corresponds to the increase in occupant density, indicating potential congestion and movement restrictions. 

Meanwhile, occupant movement at the evacuation ramp remain relatively stable, ranging from 0.5m/s to 0.9 m/s. 


##### Door Flow Rate

Door flow rate represents the number of occupants passing through a door per unit time. Door flow is influenced by door width, occupant movement, and the conditions surrounding the opening.

In Pathfinder, door usage data are automatically recorded through **Door History**. These data can be presented as Flow Rate vs Time graphs to evaluate occupant movement through doors and exits.

In this case, the relevant doors to be evaluated are the doors leading to the emergency stairs and the evacuation ramp. 

{{< research-image src="/images/research/pathfinder/pasted-image-20261206185435-0d79992c1b.png" alt="Pasted image 20261206185435" size="large" >}}



| Door                           | Clear Width (m) | Reference Flow (pers/s) SPFE | Peak Flow (pers/s) | Peak / Reference |
| ------------------------------ | --------------- | ---------------------------- | ------------------ | ---------------- |
| Emergency Door 1 – Lv 2 (blue) | 0.90            | 0.79                         | ≈1.10              | 139%             |
| Emergency Door – Lv 2 (orange) | 0.90            | 0.79                         | ≈1.00              | 127%             |
| Emergency Door 1 – Lv 3        | 0.90            | 0.79                         | ≈1.05              | 133%             |
| Emergency Door 2 – Lv 3        | 0.90            | 0.79                         | —                  | —                |
| Evacuation Ramp Door 1         | 1.70            | 1.84                         | ≈0.78              | 42%              |
| Evacuation Ramp Door 2         | 1.70            | 1.84                         | ≈0.60              | 33%              |
Based on the simulation results, the evaluated emergency stair doors have peak flow rates ranging from approximately 1.00 to 1.10 persons/s, exceeding the calculated SFPE reference flow rate of 0.79 persons/s. This indicates potential movement restrictions along the emergency stair routes.

Meanwhile, the evacuation ramp doors have peak flow rates ranging from approximately 0.60 to 0.78 persons/s, which are below the calculated SFPE reference flow rate of 1.84 persons/s. Occupant flow through these doors is relatively intermittent and occurs over a longer period, which may be associated with the assisted evacuation process.
##### Congestion

Congestion occurs when occupant movement is restricted, potentially resulting in reduced movement speed, queuing, and additional evacuation time.

{{< research-media type="youtube" id="RHyllQbac5o" title="" >}}

Based on the Congestion Contour visualization, no widespread congestion is observed throughout the evacuation process. Localized congestion is observed at Emergency Stair 1, indicated by the light blue contour.

| Parameter                                  | Result             |
| ------------------------------------------ | ------------------ |
| Total Occupants                            | 347 persons        |
| Occupants Experiencing Congestion          | 347 persons (100%) |
| Average Total Congestion Time              | 11.02 s            |
| Median Total Congestion Time               | 0.95 s             |
| Maximum Total Congestion Time              | 105.50 s           |
| Average Maximum Continuous Congestion Time | 9.28 s             |
| Maximum Continuous Congestion Time         | 103.28 s           |
Based on the Occupant Summary, the average total congestion time is 11.02 seconds, with approximately 74.6% of occupants experiencing congestion for 10 seconds or less. However, the maximum continuous congestion time reaches 103.28 seconds, indicating prolonged movement restrictions experienced by certain occupants.

Overall, congestion duration is relatively low for the majority of occupants, although prolonged congestion occurs in individual cases. These results represent the overall evacuation process and are not specific to Emergency Stair 1.


##### Conclusion 
Based on the simulation results, all 347 occupants are successfully evacuated within 678 seconds (11 minutes and 18 seconds).

The evacuation performance analysis identifies occupant accumulation, reduced movement speed, and localized congestion at Emergency Stair 1. However, no widespread congestion is observed in the spatial visualization.

Meanwhile, the evacuation ramp exhibits lower movement speeds and intermittent door flow rates associated with the assisted evacuation process.

Overall, the total evacuation time appears to be influenced primarily by the assisted evacuation process rather than widespread congestion along the evacuation routes. Therefore, optimizing assisted evacuation procedures may be more effective in reducing the total evacuation time.
