---
title: PyroSim and Pathfinder Integration
category: AEC Software
summary: Integrated fire and evacuation simulation for fire safety performance assessment.
article_type: Research
cover: /images/research/pyrosim-pathfinder-integration/pathfinder-pyrosim-3c8b406d42.png
slug: pyrosim-pathfinder-integration
date: '2026-12-07'
publish: true
---

PyroSim and Pathfinder complement each other in evaluating fire safety performance. PyroSim is used to simulate fire development and determine the **Available Safe Egress Time (ASET)**, while Pathfinder is used to simulate occupant evacuation and support the determination of the **Required Safe Egress Time (RSET)**.

**Available Safe Egress Time (ASET)** is the available period from the initiation of a fire until environmental conditions become untenable. **Required Safe Egress Time (RSET)** is the total time required for occupants to reach a designated place of safety following the initiation of a fire.

The main objective is to determine whether occupants have sufficient time to evacuate before environmental conditions become untenable.

The integration of PyroSim and Pathfinder enables the assessment of occupant evacuation performance under developing fire conditions.

The safety margin is determined by calculating the difference between ASET and RSET.

ASET and RSET must be evaluated using consistent fire scenarios, spatial boundaries, and time references.

\[ SM=ASET-RSET \]
{{< research-image src="/images/research/pyrosim-pathfinder-integration/diagram-fb80f11e7a.svg" alt="Diagram" size="large" >}}



### Simulation Integration

In PyroSim, change the Plot3D data into Pathfinder quantities. 
{{< research-image src="/images/research/pyrosim-pathfinder-integration/pasted-image-20261207105522-0a3996036c.png" alt="Pasted image 20261207105522" size="small" >}}

In Pathfinder, link the FDS data to the corresponding PyroSim simulation output (.smv file).

{{< research-image src="/images/research/pyrosim-pathfinder-integration/pasted-image-20261207105606-625111d382.png" alt="Pasted image 20261207105606" size="small" >}}

Then, load the Pathfinder simulation results into the PyroSim Results Viewer by selecting **File → Load Results**, followed by the corresponding Pathfinder results file (.pfr).

*_Tips: Check the spatial alignment of both models. The PyroSim and Pathfinder models should share the same coordinate system._*


### Pathfinder & PyroSim Results

{{< research-media type="youtube" id="FlBvJHXaklA" title="" >}}


A fire originates in one of the rooms on the upper floor of a hospital. The fire is modelled using a prescribed heat release rate (HRR) without considering fire spread to adjacent materials.

Initially, the fire compartment is enclosed. As evacuation begins, the door is opened, allowing smoke and combustion gases to propagate into the adjacent corridor and surrounding spaces.

The integration of PyroSim and Pathfinder is performed to evaluate occupant evacuation performance under developing fire conditions. PyroSim data are incorporated into Pathfinder to account for the influence of smoke visibility on occupant movement speed and to evaluate individual toxic gas exposure.

#### Available Safe Egress Time (ASET) - PyroSim
Based on the PyroSim simulation results, the ASET is determined by the earliest time at which any of the adopted tenability limits is exceeded.

{{< research-image src="/images/research/pyrosim-pathfinder-integration/pasted-image-20261207150706-b44b4efbde.png" alt="Pasted image 20261207150706" size="large" >}}

{{< research-image src="/images/research/pyrosim-pathfinder-integration/pasted-image-20261207150723-5ecdd46aeb.png" alt="Pasted image 20261207150723" size="large" >}}

{{< research-image src="/images/research/pyrosim-pathfinder-integration/pasted-image-20261207150728-a63be8e713.png" alt="Pasted image 20261207150728" size="large" >}}

{{< research-image src="/images/research/pyrosim-pathfinder-integration/pasted-image-20261207150731-0571b6e5bb.png" alt="Pasted image 20261207150731" size="large" >}}

{{< research-image src="/images/research/pyrosim-pathfinder-integration/pasted-image-20261207150735-dabf8ce61d.png" alt="Pasted image 20261207150735" size="large" >}}

Tenability assessment results for the corridor adjacent to the fire room:

| Tenability Parameter     | Acceptance Criterion | Maximum / Minimum Value | Critical Time |
| ------------------------ | -------------------- | ----------------------- | ------------- |
| Gas Temperature          | 60°C                 | ≈112°C                  | ≈14 s         |
| Visibility               | 5 m                  | ≈1.9 m                  | ≈36 s         |
| Radiant Heat Flux        | 2.5 kW/m²            | ≈0.26 kW/m²             | >120 s        |
| Toxic Gas Exposure (FED) | 0.3                  | ≈0.00016                | >120 s        |

Based on the PyroSim simulation results, the **Available Safe Egress Time (ASET)** at the monitored corridor location is approximately 14 seconds, with **gas temperature being the governing tenability parameter.**

Gas temperature exceeds the adopted tenability limit of 60°C at approximately 14 seconds, followed by visibility reaching the adopted minimum of 5 m at approximately 36 seconds. Meanwhile, radiant heat flux and FED remain below their respective tenability limits throughout the simulation period of 120 seconds.

#### Required Safe Egress Time (RSET)

For the localized ASET–RSET assessment, the required time to clear the affected corridor is determined from the Room Usage graph generated by Pathfinder.



{{< research-image src="/images/research/pyrosim-pathfinder-integration/pasted-image-20261207150401-0b13896147.png" alt="Pasted image 20261207150401" size="large" >}}


The results indicate that all occupants have cleared the affected corridor at approximately 53 seconds after the simulation begins.

#### Safety Margin

The safety margin is determined by calculating the difference between ASET and RSET.

\[ SM=ASET-RSET \]

{{< research-image src="/images/research/pyrosim-pathfinder-integration/diagram-e37800e803.svg" alt="Diagram" size="large" >}}

Safety Margin is -39 seconds. 

#### Conclusion
Based on the integrated fire and evacuation simulation results, the affected corridor has an **Available Safe Egress Time (ASET) of approximately 14 seconds** and a **local clearance time of 53 seconds**, resulting in a **negative safety margin of 39 seconds**, assuming a consistent time reference from fire ignition.

This indicates that the gas temperature exceeds the adopted tenability limit before all occupants have cleared the affected corridor. Therefore, the evacuation performance does not satisfy the adopted tenability criteria at the assessed location under the simulated fire conditions.

The assessment is limited to the evaluated fire scenario and the spatial and temporal coverage of the fire simulation and does not represent the overall fire safety performance of the building.
