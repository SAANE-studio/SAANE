---
title: PyroSim
category: AEC Software
summary: Fire dynamics simulation and tenability assessment using PyroSim
article_type: Research
cover: /images/research/pyrosim/pyrosim-thumbnail-dc539d1495.png
slug: pyrosim
date: '2026-12-05'
publish: true
---

**PyroSim** helps simulate conditions using **Fire Dynamic Simulator (FDS)** calculation engine to model fire, airflow, heat transfer, and smoke movement. The results of the simulation is temperature, visibility, and smoke spread calculation, to answer whether a corridor is safe from smoke. 

The objectives of practical fire simulation with PyroSim is to determine Available Safe Egress Time (ASET). ASET is determined by evaluating the time at which environmental conditions exceed the established tenability limits, based on the following parameters: 

| Analysis              | Objective                                                                | PyroSim/FDS Output                       |
| --------------------- | ------------------------------------------------------------------------ | ---------------------------------------- |
| Fire Size & Growth    | To examine how fire intensity develops over time                         | HRR vs Time                              |
| Temperature Exposure  | To evaluate temperature distribution and changes throughout the fire     | Temperature Slice & Device               |
| Radiant Heat Exposure | To evaluate occupant exposure to thermal radiation.                      | Radiative Heat Flux Gas Device           |
| Smoke Visibility      | To evaluate how smoke spreads and reduces visibility within the building | SOOT visibility slice & device           |
| Toxic Gas Exposure    | To evaluate the distribution of combustion gases and oxygen depletion    | CO, CO₂, O₂ concentration & FED analysis |


## Simulation Modeling

### Geometry Preparation

Geometry is required to establish **the physical building environment**. There are types of geometries to form building environment in PyroSim as follows: 

| Component          | Function                                                                              |
| ------------------ | ------------------------------------------------------------------------------------- |
| Obstruction        | Represent solid object such as walls, floors, ceilings, and furniture                 |
| Openings           | Allow air and smoke to move between connected spaces                                  |
| Vents              | Define surface boundary conditions, including fire sources and airflow inlets/outlets |
| Surfaces           | Define properties and boundary behavior assigned to obstruction or vents              |
| Computational mesh | Devides the simulation domain into cells where FDS performs calculations              |

PyroSim geometry can be created manually or generated from an imported IFC model. 



{{< research-image src="/images/research/pyrosim/pasted-image-20261202103039-e667238767.png" alt="Pasted image 20261202103039" size="large" >}}

*Tips*
- *Export the IFC model using **Internal Origin** under the Geographic Reference settings (rather than Shared Coordinates) to align the model's origin with the World Coordinate System (WCS) in Pathfinder.*
- *Simplify the BIM model prior to export by retaining only essential elements, such as floors, walls, doors, windows, ceilings/roofs, and stairs.*

After defining the floor locations and creating the FDS mesh, use Preview FDS Blocks to inspect how the geometry is represented within the computational mesh. Then, use Preview Model in Results to verify the FDS Actual Geometry. Correct any remaining geometric errors before proceeding to fire scenario development.

### Fire Modelling

To simulate a fire scenario in PyroSim, the fire conditions must first be defined. These conditions are then translated into fire parameters through fire modeling in PyroSim. 

The fire scenario and fire parameters are defined by the Fire Safety Engineer (FSE) and translated by the Fire Modeler to be simulated. 

#### Create Fire Source Geometry

The first step is to define where the fire originates and the physical area representing the fire source. 

{{< research-image src="/images/research/pyrosim/pasted-image-20261202111836-4c9a26386c.png" alt="Pasted image 20261202111836" size="small" >}}

Suppose that a fire ignites in the hospital pantry. An **obstruction** is first modeled to represent the physical object where the fire originates, in this case, a stove.

{{< research-image src="/images/research/pyrosim/pasted-image-20261202112506-dd63104a8e.png" alt="Pasted image 20261202112506" size="small" >}}

However, not the entire stove surface acts as the fire source. Therefore, a **Vent** is used to define a smaller area on the stove burner. A Vent is a 2D surface used to apply specific boundary conditions.
#### Define Combustion Reaction (REAC)

{{< research-image src="/images/research/pyrosim/pasted-image-20261202133032-aa5d2d61b7.png" alt="Pasted image 20261202133032" size="medium" >}}

Combustion Reaction (REAC) defines the chemical characteristics of the fuel and how it reacts with oxygen to release heat and produce combustion products through **Model → Edit Reactions**. Under the **Gas-phase Reactions** category, select an appropriate fuel reaction from the **property library** based on the type of fuel involved in the fire scenario.

Suppose that a fire originates from an LPG stove in the hospital pantry. Since propane is one of the main components of LPG, the **FDS6 PROPANE** reaction can be selected from the **Gas-phase Reactions** library as a simplified representation of the fuel.

This reaction defines the combustion characteristics of propane, but does not determine the fire size or growth rate.
#### Define Burner Surface (SURF)

{{< research-image src="/images/research/pyrosim/pasted-image-20261202150545-e33b7a8b9c.png" alt="Pasted image 20261202150545" size="medium" >}}

Burner Surface defines the intensity of the fire by specifying its **Heat Release Rate per Unit Area (HRRPUA)**. The HRR is determined based on the selected fire scenario, experimental data, or justified design assumptions. These parameters are configured under **Model → Edit Surface Properties**, by creating a Burner Surface and adjusting its Heat Release settings.

The **Heat Release Rate per Unit Area (HRRPUA)** is calculated by dividing the Heat Release Rate (HRR) by the fire source area.

The HRR represents the amount of heat energy released by a fire per unit of time. For example HRR of Propane is 464kW. 
$$
HRR = 0.01 \times 46{,}400 = 464 \text{ kW}
$$

The HRRPUA is then calculated based on the fire source area:

$$
HRRPUA = \frac{HRR}{A_f}
$$

Where:

- $A_f$ = Fire source area (m²)

$$
HRRPUA = \frac{464}{0.25} = 1{,}856 \text{ kW/m}^2
$$


However, **the design HRR and its growth profile should be determined and justified by the Fire Safety Engineer (FSE)** based on the selected fire scenario, experimental data, or engineering calculations. The fire modeler then uses these values to configure the Burner Surface in PyroSim.

#### Assign Surface to Fire Source

The fire has already been defined through its parameters but has not yet been assigned to the physical model. Therefore, the previously created Burner Surface must be assigned to the Vent by double-clicking the Vent and selecting the appropriate Burner Surface.

{{< research-image src="/images/research/pyrosim/pasted-image-20261202150833-971a9f64d5.png" alt="Pasted image 20261202150833" size="medium" >}}

#### Surface Properties

Material properties define how physical materials respond to heat exposure, including their ability to absorb, store, and conduct heat. After defining the fire source through the Burner Surface, the thermal response of **materials surrounding the fire** must be considered. 

Obstruction materials that should be defined (rather than using the default INERT surface) are **those whose thermal response may significantly affect the fire scenario,** such as materials that absorb and transfer heat or combustible materials that may contribute to fire development.

{{< research-image src="/images/research/pyrosim/pasted-image-20261202154135-cd996e95f3.png" alt="Pasted image 20261202154135" size="medium" >}}

IFC surface information is automatically imported as surfaces with editable specifications. 

There are several surface types available in PyroSim. Basic and Layered surfaces can be used to represent building elements. Basic surfaces represent inert surfaces without detailed material properties and default temperature. Layered surfaces allow users to assign one or more materials with specified thicknesses and physical properties, enabling more detailed simulation of heat transfer and material behavior. 

#### Defining Materials

The physical properties of each material must first be defined separately in the **Materials category** before being assigned to a layered surface. 

Only materials with significance thermal characteristic or combustion behavior is significant to the fire scenario should be modeled, as follows: 

**Non-Combustible Materials**
The following are non-combustible materials relevant to modeling due to their significance in heat absorption, storage, and transfer. 

| Material        | Building Element         |
| --------------- | ------------------------ |
| Concrete        | Wall, Column, Beam, Slab |
| Brick/AAC Block | Wall                     |
| Gypsum          | Ceiling, Wall Partition  |
| Glass           | Window, Glass Partition  |
| Steel           | Structure, Door, Frame   |
| Ceramic         | Floor, Wall Finishes     |
| Alumunium       | Frame, Panel             |


**Combustible Materials**
The following are combustible materials that have the potential to act as fuel in a fire. 

| Material          | Building Element       |
| ----------------- | ---------------------- |
| Plywood           | Furniture, Wall Panel  |
| Timber            | Door, Frame, Furniture |
| Polyurethane Foam | Bed, Sofa, Chair       |
| Polyester         | Curtain                |
| PVC               | Cable, Vinyl Flooring  |
| Plastic           | Furniture              |
| Paper             | Documents              |

|
Depending on the simulation objectives, materials can be modeled using two approaches: 
1. **Thermal Properties Only**: Calculate the thermal response of materials to heat exposure without modeling material combustion.
2. **Thermal Properties and Pyrolisis**: Calculate material decomposition due to heat exposure and the release of decomposition products, which may include combustible gases.  

{{< research-image src="/images/research/pyrosim/pasted-image-20261203094419-a8ce20c571.png" alt="Pasted image 20261203094419" size="small" >}}


#### Assigning Material to Surface


{{< research-image src="/images/research/pyrosim/pasted-image-20261203092300-8b2c4e0c35.png" alt="Pasted image 20261203092300" size="medium" >}}

Once the materials have been defined, the relevant surfaces can be changed from Basic to Layered. Material thickness and material composition can then be specified in the Material Layers tab using the corresponding Material ID. 

The assigned material properties will apply to all objects referencing the same Surface ID. 

### Ventilation & Boundary Conditions

After defining the fire source and material properties, ventilation and boundary conditions must be considered.

Ventilation determines how air enters, exits, and circulates within the building, while boundary conditions define how gases and heat interact with the boundaries of the computational domain and solid surfaces.

Ventilation can influence fire development, oxygen availability, smoke movement, and heat distribution.

In PyroSim, ventilation can be represented through **natural openings, Supply and Exhaust Surfaces, and HVAC systems.**

##### Natural Opening

Natural openings allow air and smoke to move naturally through building openings, such as doors and windows.

{{< research-image src="/images/research/pyrosim/diagram-7c4d6df514.svg" alt="Diagram" size="small" >}}


In PyroSim, internal openings can be represented through geometric openings or Holes, while openings to the external environment at the computational domain boundary can be represented using the OPEN Surface.

##### Supply and Exhaust Surfaces
{{< research-image src="/images/research/pyrosim/diagram-1c08ccad3c.svg" alt="Diagram" size="small" >}}

Supply and Exhaust Surfaces are used to represent mechanical ventilation without modeling the entire duct network.

| Surface Type | Function                                  | Application                                             |
| ------------ | ----------------------------------------- | ------------------------------------------------------- |
| Supply       | Introduces air into the simulation domain | Fresh air supply, make-up air, stairwell pressurization |
| Exhaust      | Removes gas from the simulation domain    | Exhaust fan, smoke exhaust, return air.                 |

Supply Surfaces introduce air into the simulation domain, while Exhaust Surfaces remove air, smoke, and other gases from the domain.

The airflow characteristics can be defined through parameters such as velocity, volume flow rate, and mass flow rate. The defined surfaces are then assigned to Vents at the corresponding locations.

##### HVAC System
{{< research-image src="/images/research/pyrosim/diagram-d125593711.svg" alt="Diagram" size="small" >}}

HVAC networks provide a more detailed representation of mechanical ventilation systems.

Unlike Supply and Exhaust Surfaces, HVAC networks allow users to represent airflow through interconnected components, including ducts, nodes, fans, and dampers.

This approach allows airflow distribution, pressure losses, and ventilation system operation to be considered during a fire simulation.



### Devices & Controls

Devices are used to measure environmental conditions, detect fires, and represent fire protection equipment such as sprinklers and nozzles.

In PyroSim, Devices can be used alongside Controls, which define when and under what conditions devices, systems, or building elements are activated or deactivated.

The simulation results can be used to evaluate fire development, environmental conditions, and the effectiveness of fire protection systems in increasing ASET and supporting the determination of RSET.

#### Devices
Devices in PyroSim are used to measure environmental conditions, detect fires, and represent fire suppression equipment. Based on their functions, devices can be grouped into three categories: **Fire Detection Devices, Fire Suppression Devices, and Measurement Devices**.

**Fire Detection Devices** are used to detect fires based on environmental conditions such as smoke concentration and temperature. In PyroSim, one of the main objectives of modelling fire detection devices is to determine the **Detection Time**, which is the time elapsed from the start of a fire until it is detected.

There are several types of fire detectors, including smoke detectors, heat detectors, beam detectors, and aspirating smoke detectors.

{{< research-image src="/images/research/pyrosim/pasted-image-20261203123543-d5e68d0a9a.png" alt="Pasted image 20261203123543" size="small" >}}

**Smoke detector** operates based on Smoke Obscuration, which is the percentage of light attenuation caused by smoke per unit distance (%/m). The more smoke enters the detector's sensor area, the higher the obscuration becomes, triggering the detector's activation. 

**Heat Detector** detects fire based on thermal response. There are two parameters including Activation Temperature, which is the temperature of the sensing element that triggers activation, and Response Time Index (RTI), which characterizes how quickly the sensing element responds to hot gases.

{{< research-image src="/images/research/pyrosim/pasted-image-20261203133209-edfe16e17b.png" alt="Pasted image 20261203133209" size="large" >}}

The activation time depends on the RTI, surrounding gas temperature, and gas velocity.



**Fire Suppression Devices** are used to discharge suppression agents to control fire development. These include sprinklers and nozzles, which can be activated based on thermal response or predefined control conditions.


{{< research-image src="/images/research/pyrosim/pasted-image-20261203134756-0c224cff72.png" alt="Pasted image 20261203134756" size="large" >}}


Another type of device that can be added is the **Measurement Device**, which can be configured to measure gas-phase, solid-phase, and other physical quantities during a fire simulation.

Measurement Devices are used to monitor and record physical quantities such as gas temperature, visibility, gas concentration, radiant heat flux, and Fractional Effective Dose (FED). The recorded data can be used to evaluate fire development, assess tenability conditions, and determine the Available Safe Egress Time (ASET).

#### Activation Controls

**Activation Controls** are used to define when and under what conditions a system or building element is activated or deactivated during a fire simulation.

Activation Controls can operate independently based on a specified simulation time or in response to signals received from Devices. Examples include door opening and closing, glass breaking, smoke curtain deployment, smoke exhaust operation, and pressurization system activation.

{{< research-image src="/images/research/pyrosim/pasted-image-20261203141141-f2c28475b3.png" alt="Pasted image 20261203141141" size="small" >}}

**Input Type** determines the condition that triggers the action.

| Input Type       | Function                                                                  | Example                                          |
| ---------------- | ------------------------------------------------------------------------- | ------------------------------------------------ |
| Time             | based on a specified simulation time                                      | door opening at 60s                              |
| Detector         | based on detector activation                                              | exhaust operates after smoke detector activation |
| Deadband Control | based on upper and lower threshold to control activation and deactivation | fan starts at 60°C and stop at 40°C              |
| Manual           | defines control logic by manually specifying FDS CTRL records             | combination of multiple triggering conditions    |

**Action to Perform** determines what happens to the controlled object when the triggering condition is met.

| Object                    | Activate         | Deactivate                  |
| ------------------------- | ---------------- | --------------------------- |
| Door Obstruction          | Door closes      | Door opens                  |
| Window Obstruction        | Glass is present | Glass is removed (breaking) |
| Exhaust and supply vent   | on               | off                         |
| Smoke Curtain Obstruction | curtain deploys  | curtain is removed          |

The controlled objects can be assigned by clicking the "nothing" hyperlink and selecting the designated objects.

A time delay can also be specified, where applicable, to represent the delay between detector activation and the corresponding system response.

### Measurement & Output Setup

In PyroSim, simulation outputs can be presented in two forms, that is time-history graphs and spatial visualizations.  

##### **Time History Graphs**
{{< research-image src="/images/research/pyrosim/pasted-image-20261205173100-26b64db530.png" alt="Pasted image 20261205173100" size="small" >}}


Time-history graphs displays how a specific parameter changes over time. The data are obtained from **measurement devices** placed at designated locations and automatic FDS outputs. 

##### **Spatial Visualizations**

Spatial visualizations display the distribution and propagation of physical parameters throughout the building over time. There are some spatial scope to obtain simulation data, including: 


| {{< research-image src="/images/research/pyrosim/diagram-3e37f34162.svg" alt="Diagram" size="small" >}}                                                                                                                                                                                              | **Boundary Quantities - Surface**<br><br>Display the distribution of parameters on obstruction surfaces, such as wall surface temperature and heat flux.                   |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| {{< research-image src="/images/research/pyrosim/diagram-fe221b7288.svg" alt="Diagram" size="small" >}} | **Plot3D Data — Volume**<br><br>Stores the distribution of parameters throughout a three-dimensional domain, allowing volumetric analysis and integration with Pathfinder. |
| {{< research-image src="/images/research/pyrosim/diagram-25fc1d6584.svg" alt="Diagram" size="small" >}}                                                                                                                                                                                            | **2D Slices - Plane**<br><br>Display the distribution of parameters across a two-dimensional plane.                                                                        |

Both time-history graphs and spatial visualizations complement each other. Time-history graphs are primarily used to determine when tenability limits are reached, while spatial visualizations help identify where hazardous conditions occur and how they propagate throughout the building.

The measurement devices and output methods relevant to the simulation objectives are presented in the following table:

| Analysis                | Measurement & Output Setup                                 | Output                                                     | Location in Results Viewer                             | Reading Results                                                                                                    |
| ----------------------- | ---------------------------------------------------------- | ---------------------------------------------------------- | ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------ |
| Fire Size & Growth      | Automatic FDS output                                       | HRR (kW) vs Time                                           | XY Plot Data → HRR CSV                                 | Identify fire intensity, peak HRR, average HRR, and fire development.                                              |
| Temperature             | Gas-phase Device: Temperature; 2D Slice: Temperature       | Temperature (°C) vs Time & Spatial Distribution            | DEVC CSV → TEMP_01, TEMP_02; 2D Slices → Temperature   | Identify temperature distribution, peak temperature, and time to tenability limit.                                 |
| Radiant Heat Exposure   | Gas-phase Device: Radiative Heat Flux Gas                  | Radiant Heat Flux (kW/m²) vs Time                          | DEVC CSV → RAD_01, RAD_02                              | Identify occupant radiant heat exposure and time to tenability limit.                                              |
| Smoke Visibility        | Gas-phase Device: Visibility; 2D Slice: Soot Visibility    | Visibility (m) vs Time & Spatial Distribution              | DEVC CSV → VIS_01, VIS_02; 2D Slices → Soot Visibility | Identify visibility reduction, smoke propagation, and time to tenability limit.                                    |
| Toxic Gas Concentration | Gas-phase Device & 2D Slice: Volume Fraction (CO, CO₂, O₂) | Gas Concentration (mol/mol) vs Time & Spatial Distribution | DEVC CSV → CO, CO2, O2; 2D Slices → Volume Fraction    | Identify toxic gas accumulation and oxygen depletion.                                                              |
| Toxic Gas Exposure      | Gas-phase Device: FED                                      | FED (dimensionless) vs Time                                | DEVC CSV → FED_Room, FED_Corridor                      | Evaluate cumulative toxic gas exposure and time to FED limit.                                                      |
| Fire Detection          | Smoke Detector & Heat Detector                             | Smoke Obscuration (%/m) & Link Temperature (°C) vs Time    | DEVC CSV → SD_01, HD_01                                | Determine detector activation time based on specified activation thresholds.                                       |
| Fire Suppression        | Sprinkler Device                                           | Sprinkler Link Temperature (°C) vs Time                    | DEVC CSV → SPK_01                                      | Determine sprinkler activation time and evaluate suppression effectiveness using HRR and environmental conditions. |

### Run Simulation & Review Results
#### 1. Simulation Scenario
The fire simulation was conducted to evaluate fire development, smoke propagation, thermal conditions, and occupant evacuation safety under the designated fire scenario. 
{{< research-image src="/images/research/pyrosim/pasted-image-20261204105737-edc892b0f0.png" alt="Pasted image 20261204105737" size="medium" >}}

| Parameter                                | Description                                            |
| ---------------------------------------- | ------------------------------------------------------ |
| Fire Location                            | Level 3 - Pantry                                       |
| Fuel                                     | Propane                                                |
| Design Fire Size                         | 146.63 kW                                              |
| Heat Release Rate per Unit Area (HRRPUA) | 1,856 kW/m²                                            |
| Simulation Duration                      | 60s                                                    |
| Fire Detection System                    | Smoke & Heat Detectors                                 |
| Fire Suppression System                  | Automatic Sprinkler                                    |
| Ventilation Condition                    | OPEN mesh boundaries, without mechanical smoke exhaust |


Tenability (based on Singapore Fire Safety Engineering Guidelines 2025)

| Parameter                     | Acceptance Criteria |
| ----------------------------- | ------------------- |
| Lower Layer Smoke Temperature | ≤ 60°C              |
| Radiative Heat Flux           | ≤ 2,5 kW/m²         |
| Visibility                    | > 10 m              |
| Toxic Gas FED                 | ≤ 0,3               |
#### 2. Fire Simulation Results
##### 2.1. Fire Size & Growth


{{< research-image src="/images/research/pyrosim/pasted-image-20261205132342-ca775ad546.png" alt="Pasted image 20261205132342" size="large" >}}

| Parameter           | Result     |
| ------------------- | ---------- |
| Peak HRR            | 337.058 kW |
| Time to Peak HRR    | 3 s        |
| Average HRR         | 292.18 kW  |
| Final HRR           | 314.31 kW  |
| Simulation Duration | 120 s      |



**Fire Development**

| Phase                    | Time         | Description                                             |
| ------------------------ | ------------ | ------------------------------------------------------- |
| Fire Initiation & Growth | 0-3s         | HRR increases rapidly from zero to approximately 290 kW |
| Steady Burning           | 3-120s       | HRR remains relatively stable with minor fluctuations   |
| Fire Decay               | Not Observed |                                                         |

##### 2.2. Temperature

{{< research-media type="youtube" id="[TMqtJb1xPzI](https://youtu.be/TMqtJb1xPzI)" title="" >}}

{{< research-image src="/images/research/pyrosim/pasted-image-20261205133254-eea14b922b.png" alt="Pasted image 20261205133254" size="large" >}}

*Room Temperature*

{{< research-image src="/images/research/pyrosim/pasted-image-20261205133308-11e5536d58.png" alt="Pasted image 20261205133308" size="large" >}}

*Corridor Temperature*

| Parameter                | TEMP_01 (Fire Room) | TEMP_02 (Corridor) |
| ------------------------ | ------------------- | ------------------ |
| Initial Temperature      | 20 °C               | 20 °C              |
| Peak Temperature         | 215 °C              | 23.3 °C            |
| Time to Peak Temperature | 41 s                | 72 s               |
| Final Temperature        | 117 °C              | 21 °C              |
| Maximum Temperature Rise | 195 °C              | 3.3 °C             |
| Time to 60°C (ASET)      | 2-3s                | not reached        |



Temperature is measured using **gas-phase devices** with the Temperature quantity. The temperature in the fire room starts at 20°C and increases rapidly during the initial stage of the fire, followed by gradual heat accumulation, reaching a peak temperature of approximately 215°C at 41 seconds. The temperature reaches the adopted tenability limit of 60°C at approximately 3 seconds. Meanwhile, the corridor temperature remains relatively stable throughout the simulation, ranging from approximately 19.7°C to 23.3°C.

##### 2.3. Heat Exposure

{{< research-media type="youtube" id="Q21zQLcGD04" title="" >}}
{{< research-image src="/images/research/pyrosim/pasted-image-20261205163609-fca6f2e1e6.png" alt="Pasted image 20261205163609" size="large" >}}

*Radiant Heat Devices inside the Room*

{{< research-image src="/images/research/pyrosim/pasted-image-20261205163646-69c44b20c1.png" alt="Pasted image 20261205163646" size="large" >}}

*Radiant Heat Devices in the Corridor*

| Building Element         | Fire Room (RAD_01) | Corridor (RAD_02) |
| ------------------------ | ------------------ | ----------------- |
| Initial Heat Flux        | 0 kW/m²            | 0  kW/m²          |
| Peak Heat Flux           | 4.9 kW/m²          | 0.003  kW/m²      |
| Time to Peak             | 95 s               | 86 s              |
| Final Heat Flux          | 1.85  kW/m²        | 0.0021  kW/m²     |
| Tenability Criterion     | 2.5  kW/m²         | 2.5  kW/m²        |
| Time to Tenability Limit | 93 s               | Not reached       |


Radiant heat exposure is measured using **gas-phase devices** with Radiative Heat Flux Gas quantity. The radiant heat flux inside the room reaching a peak of approximately 4.9  kW/m² at 95 seconds. The radiant heat flux first exceeds the adopted tenability limit of 2.5  kW/m² at 93 seconds. Meanwhile, the radiant heat flux in the corridor remains negligible throughout the simulation. 

##### 2.4. Smoke Visibility

{{< research-media type="youtube" id="qP0bOTMjqZc" title="" >}}

{{< research-image src="/images/research/pyrosim/pasted-image-20261205145718-f40b82020b.png" alt="Pasted image 20261205145718" size="large" >}}

*Visibility inside Room*

{{< research-image src="/images/research/pyrosim/pasted-image-20261205145740-8674d2cb2b.png" alt="Pasted image 20261205145740" size="large" >}}


*Visibility in the Corridor*

Smoke propagation was evaluated based on smoke distribution and visibility reduction within the building, particularly along evacuation routes.

| Parameter                | Fire Room | Corridor |
| ------------------------ | --------- | -------- |
| Initial Visibility       | 30m       | 30m      |
| Minimum Visibility       | 1m        | 30m      |
| Final Visibility         | 1m        | 30m      |
| Tenability Limit         | 5m        | 10m      |
| Time to Tenability Limit | 2-3s      | >120s    |



Smoke visibility is measured using **gas-phase devices** with Visibility quantity based on the light extinction due to soot particles. The visibility inside the fire room starts at 30m and decreases rapidly during the initial stage of the fire, followed by a gradual reduction due to smoke accumulation, reaching 1m at the end of the simulation. The visibility falls below the adopted tenability limit of 5m at approximately 2-3 seconds. Meanwhile, the corridor visibility remains constant at 30m throughout the simulation and does not fall below the tenability limit. 


##### 2.5. Toxic Gas Concentration

{{< research-media type="youtube" id="MBgn06mmt9Y" title="" >}}


{{< research-image src="/images/research/pyrosim/pasted-image-20261205161657-18d815ad24.png" alt="Pasted image 20261205161657" size="large" >}}
{{< research-image src="/images/research/pyrosim/pasted-image-20261205161715-5ae2ea6c78.png" alt="Pasted image 20261205161715" size="large" >}}
{{< research-image src="/images/research/pyrosim/pasted-image-20261205161735-0296a7d3f7.png" alt="Pasted image 20261205161735" size="large" >}}

{{< research-image src="/images/research/pyrosim/pasted-image-20261205161930-51b90f1a84.png" alt="Pasted image 20261205161930" size="large" >}}

| Parameter | Initial | Peak/Minimum | Final  |
| --------- | ------- | ------------ | ------ |
| CO        | 0 ppm   | 73 ppm       | 61 ppm |
| CO₂       | 0%      | 2.7%         | 2.3%   |
| O₂        | 20.8%   | 13.5%        | 14.7%  |
| FED       | 0       | 0.01         | 0.01   |



Toxic gas exposure is evaluated using gas-phase devices with the Volume Fraction quantity for CO, CO₂, and O₂. The CO and CO₂ concentrations inside the fire room generally increase throughout the simulation, reaching peak concentration of 73 ppm and 2.7%. Meanwhile the O₂ concentration decreases from approximately 20.8% to 13.5%, indicating oxygen depletion. The FED value gradually increases throughout the simulation, reaching approximately 0.01 at 120 seconds. This remains below the adopted FED tenability limit of 0.3 throughout the simulation. 

##### 2.6. Fire Protection System Response

{{< research-image src="/images/research/pyrosim/pasted-image-20261205161955-8bb1f383fe.png" alt="Pasted image 20261205161955" size="large" >}}

{{< research-image src="/images/research/pyrosim/pasted-image-20261205162018-04a997e226.png" alt="Pasted image 20261205162018" size="large" >}}

{{< research-image src="/images/research/pyrosim/pasted-image-20261205162034-2a06471ebe.png" alt="Pasted image 20261205162034" size="large" >}}

| Fire Protection System | Activation Criteria | Activation Time |
| ---------------------- | ------------------- | --------------- |
| Smoke Detector         | 3.28%/m             | 3-4s            |
| Heat Detector          | 57°C                | 38s             |
| Automatic Sprinkler    | 68°C                | 42s             |

#### 3. Available Safe Egress Time (ASET)
ASET was evaluated by determining the earliest time at which any applicable tenability criterion was exceeded along the evaluated evacuation routes.

| Tenability Parameter     | Acceptance Criterion | Critical Time |
| ------------------------ | -------------------- | ------------- |
| Gas Temperature          | 60 °C                | 3s            |
| Visibility               | 5 m                  | 2-3s          |
| Radiant Heat Exposure    | 2.5 kW/m²            | 93s           |
| Toxic Gas Exposure (FED) | 0.3                  | >120s         |

Evacuation safety was evaluated by comparing the available safe egress time with the required safe egress time.

$$
ASET = \min(t_T, t_V, t_R, t_{FED})
$$

- $t_T$ = Time to temperature tenability limit
- $t_V$ = Time to visibility tenability limit
- $t_R$ = Time to radiant heat flux tenability limit
- $t_{FED}$ = Time to Fractional Effective Dose (FED) limit

Based on the tenability analysis, **the Available Safe Egress Time (ASET) inside the fire room is approximately 2–3 seconds**, with smoke visibility and gas temperature being the governing tenability parameters. Meanwhile, **the monitored corridor location remains tenable** throughout the simulation period of 120 seconds, indicating limited exposure to fire hazards under the simulated closed-door scenario. Subject to confirmation of the corridor FED results, the ASET at this location exceeds 120 seconds.
