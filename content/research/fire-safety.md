---
title: Fire Safety Engineering
category: Analysis
summary: The fundamental of fire, heat, smoke, and evacuation assessment
article_type: Research
slug: fire-safety
date: '2026-12-01'
publish: true
cover: /images/research/fire-safety/pasted-image-20261201113126-5ed5710804.png
---

{{< research-image src="/images/research/fire-safety/pasted-image-20261201113126-5ed5710804.png" alt="Pasted image 20261201113126" size="large" >}}

Fire Safety Engineering focuses on understanding fire risks, how fires develop, how they affect buildings and people, and how fire protection strategies can reduce these risks. The objective of fire safety engineering is to prevent and manage fire. 

### Understanding Fire

Fire is a chemical process of combustion that releases energy in the form of heat and light. It occurs when a fuel reacts with an oxidizing agent, typically oxygen. Fire is sustained by four essential elements: fuel, heat, oxidizer, and chemical chain reaction (fire tetrahedron). 
{{< research-image src="/images/research/fire-safety/pasted-image-20261130101229-a37580af6d.png" alt="Pasted image 20261130101229" size="small" >}}

| Element        | Role                                                         | Example                                                  |
| -------------- | ------------------------------------------------------------ | -------------------------------------------------------- |
| Fuel           | provides combustible material that reacts and release energy | wood, mattress foam, plastic                             |
| Heat           | initiates and sustains the combustion process                | heat from electrical equipment or other ignition sources |
| Oxidizer       | supports the combustion reaction, typically oxygen           | oxygen in the air                                        |
| Chain Reaction | a self-sustaining chemical reaction that maintains the flame | free radical reactions within the flame                  |

### Fire Size and Growth

A fire in an enclosed space can develop through five stages over time, as described by the SPFE. 
{{< research-image src="/images/research/fire-safety/pasted-image-20261130102737-8d7cf67d41.png" alt="Pasted image 20261130102737" size="medium" >}}

| Stage           | Description                                                                                                      |                        |
| --------------- | ---------------------------------------------------------------------------------------------------------------- | ---------------------- |
| Ignition        | A fire starts from an ignition source                                                                            | fuel-controlled        |
| Growth          | The fire grows and may spread to surrounding combustible materials                                               | fuel-controlled        |
| Flashover       | A rapid transition in which most exposed combustible surfaces within the compartment become involved in the fire | transition             |
| Fully Developed | The fire is fully developed, with intense heat release and severe thermal conditions within the compartment.     | ventilation controlled |
| Decay           | Fire intensity decreases due to fuel depletion or reduced oxygen availability                                    | fuel controlled        |


{{< research-image src="/images/research/fire-safety/pasted-image-20261130102435-f1756f4d57.png" alt="Pasted image 20261130102435" size="medium" >}}

Throughout its development, a fire can be either fuel-controlled or ventilation controlled. 
During the ignition and growth stages, oxygen is generally sufficient, and fire development is primarily controlled by the characteristics of the fuel. 

As the fire grows, more combustible materials become involved, increasing the demand for oxygen.

When the oxygen demand exceeds the available supply, the fire transitions from fuel-controlled to ventilation-controlled. 

Eventually, as the fuel is consumed and the oxygen demand decreases, the fire may become fuel-controlled again as it enters the decay stage. 

###### Heat Release Rate

Heat Release Rate is the rate at which thermal energy is released during combustion, expressed in kilowatt (kW) or megawatt (MW). In other words, HRR is a measure of fire size and intensity, while HRRPUA (Heat Release Rate Per Unit Area) describes the rate of thermal energy released per unit area of a burning surface. 

$$
\dot{Q} = \dot{m}_f \times \Delta H_{c,\mathrm{eff}}
$$

HRR can be estimated by multiplying the fuel burning rate (kg/s) and effective heat of combustion (kJ/kg). The fuel burning rate describes how fast fuel is consumed during combustion, while effective heat of combustion describes how much thermal energy is released from each kilogram of fuel consumed. 

After defining the fire source, PyroSim/FDS can be used to examine how the Heat Release Rate (HRR) develops throughout the simulation. 



### Temperature and Fire Environment

When a fire occurs inside an enclosed space, the walls, ceiling, floor, and openings influence its development. Unlike an open fire, a compartment fire is affected by heat accumulation, ventilation, and surrounding surfaces. Therefore two fires with identical HRR can produce different compartment temperatures. 

Heat moves through three mechanisms: 
- Conduction: heat transfer through materials
- Convection: heat transfer involving moving gases or liquids
- Radiation: energy transfer through electromagnetic waves. 

{{< research-image src="/images/research/fire-safety/pasted-image-20261130113228-f9ccbb7ada.png" alt="Pasted image 20261130113228" size="small" >}}
###### Heat Generation
A fire releases energy through combustion, measured as Heat Release Rate (HRR). But where does this heat go? Some energy heats the surrounding gases, some is transferred to nearby surfaces, and some is emitted as thermal radiation. 

###### Fire Plume
As gases near the fire become hotter, the air density decreases, causing them to rise due to bouyancy. This rising flow of hot gases is called a fire plume. As it rises, it entrains surrounding air. 

###### Ceiling Jet
When the rising plume reaches the ceiling, it spreads horizontally beneath it. This flow is called a ceiling jet, which can rapidly transport heat and combustion products across the ceiling. 

###### Hot Gas Layer
As the fire continues, hot gases may accumulate beneath the ceiling, forming a hot upper gas layer. This creates temperature stratification: the upper part of the room is generally hotter than the lower part. 

As hot gases rise and accumulate beneath the ceiling, temperatures become unevenly distributed throughout the compartment. The upper region is generally hotter than the lower region.

Compartment temperatures depend on the fire's Heat Release Rate (HRR), ventilation, room geometry, and heat transfer to surrounding surfaces. Consequently, temperatures vary with location, height, and time.

### Heat Exposure

{{< research-image src="/images/research/fire-safety/pasted-image-20261130114445-5ff1fd9c67.png" alt="Pasted image 20261130114445" size="large" >}}

Heat exposure causes a material to receive thermal energy. For example, when a fire burns near a wall, the fire releases thermal energy that is transferred to the wall through radiation and convection. As the wall absorbs heat, its temperature begins to rise. The rate at which the wall receives heat per unit surface area is known as **Heat Flux**.

Heat flux is not the same as temperature. Temperature describes how hot something is and is typically measured in degrees Celsius (°C), while heat flux describes the rate of heat transfer per unit area and is typically measured in kW/m².

Temperature represents a thermal condition, while heat flux represents the rate of thermal energy transfer per unit area.

A surface exposed to a fire or a heat source receives incident heat flux. However, not all of the incoming heat is absorbed by the surface. Some of the incident radiation is absorbed, while the rest may be reflected. The absorbed portion is called absorbed heat flux.

Heat exposure depends on several factors, including fire characteristics (HRR), exposure conditions (surface location, orientation, etc.), and surface properties (absorptivity, emissivity, thermal conductivity, etc.).

Heat exposure can be evaluated by examining the distribution of heat flux across building surfaces and how it changes throughout a fire. in PyroSim/FDS, two primary outputs can be analyzed including: 
1. **Net Heat Flux Boundary**
	{{< research-image src="/images/research/fire-safety/pasted-image-20261130134259-7385fb1e15.png" alt="Pasted image 20261130134259" size="medium" >}}
	Visualizes the distribution of net heat transfer across exposed surfaces, identifying areas experiencing greater thermal exposure
2. **Heat Flux Time History**
	{{< research-image src="/images/research/fire-safety/pasted-image-20261130134307-c454b53f56.png" alt="Pasted image 20261130134307" size="medium" >}}
	Shows how heat flux changes throughout the simulation, including peak values and periods of increased exposure
### Smoke Visibility

{{< research-image src="/images/research/fire-safety/pasted-image-20261130151757-8f87acfa6e.png" alt="Pasted image 20261130151757" size="medium" >}}

Smoke visibility refers to how far a person can see through smoke. Smoke contains particles that interact with light in two ways, which is absorption when smoke particles absorb some light, and scattering when smoke particles redirect light. Smoke visibility is important for fire safety because it affects how occupants navigate and respond during evacuation. Three major consequences are: 
1. Wayfinding: occupants may struggle to identify exit signs, doors, and escape routes
2. Movement Speed: reduced visibility can slow down occupant movement
3. Disorientation: occupants may become confused, choose incorrect routes, or stop moving. 
Reduced visibility is not a direct lethal hazard by itself. However, it can increase evacuation time and prolong exposure to toxic smoke. 

As smoke density increases, visibility generally decreases. This relationship can be explain using the extinction coefficient. This coefficient measures the attenuation of light by smoke per unit distance. 

The following aspect can be used to measure visibility: 
{{< research-image src="/images/research/fire-safety/pasted-image-20261130152353-793ae7e9d3.png" alt="Pasted image 20261130152353" size="medium" >}}

1. Visibility Distribution (SOOT Visibility Slice)
	Showing location with visibility deficiency inside building

2. Visibility Over Time (Device Time History)
	showing visibility vs time 

3. Soot Density Distribution
	showing density distribution

### Toxic Exposure

When a material is combusted, the combustion process ignites gas that is dangerous to breathe, including: 

| Parameter              | Meaning                                              | Relevance                                                       |
| ---------------------- | ---------------------------------------------------- | --------------------------------------------------------------- |
| CO - Carbon Monoxide   | Toxic gas produced during combustion                 | Can impair oxygen transport in the body                         |
| CO2 - Carbon Dioxide   | Combustion product                                   | Elevated levels can increase breathing rate and affect exposure |
| O2 - Oxygen            | Oxygen available in the air                          | Reduced concentration can cause hypoxia                         |
| HCN - Hydrogen Cyanide | Toxic gas produced by some nitrogen containing fuels | Can interfere with cellular oxygen use                          |


These substance can be measure in PyroSim/FDS using gas concentration slice and gas concentration time history. Gas concentration slice identifies areas with high concentration of combustion gases or reduced oxygen while gas concentration time history shows gas concentration change at selected locations. 


### Smoke Management
 Smoke management is a strategy of the building design and engineered systems to control smoke movement and reduce its impact on occupants, escape routes, and building operations.

Smoke movement drives by buoyancy, stack effect, wind pressure, and mechanical ventilation. 

{{< research-image src="/images/research/fire-safety/pasted-image-20261130163753-cf60ecee39.png" alt="Pasted image 20261130163753" size="medium" >}}

**Bouyancy**
Hot smoke is generally less dense than surrounding air, causing it to rise and create pressure difference. 

{{< research-image src="/images/research/fire-safety/pasted-image-20261130164149-a5fb86be29.png" alt="Pasted image 20261130164149" size="small" >}}

**Stack Effect**
Differences between indoor and outdoor temperatures can drive vertical airflow through shafts and stairwells. 

{{< research-image src="/images/research/fire-safety/pasted-image-20261130164236-8c7b8ac2e4.png" alt="Pasted image 20261130164236" size="small" >}}

**Wind Pressure**
Wind creates pressure differences around the building, influencing airflow through openings

{{< research-image src="/images/research/fire-safety/pasted-image-20261130164339-19502b4722.png" alt="Pasted image 20261130164339" size="small" >}}

**Mechanical Ventilation**
HVAC systems, fans, and exhaust systems can move air and smoke between spaces. 


#### Smoke Management Strategies
There are four main approaches: 
1. **Compartmentation - Contain Smoke**
	{{< research-image src="/images/research/fire-safety/pasted-image-20261201081057-6f0377abc2.png" alt="Pasted image 20261201081057" size="small" >}}
	physical barriers, walls, doors, and sealed penetrations limit smoke movement between spaces.
2. **Smoke Exhaust - Remove Smoke**
	{{< research-image src="/images/research/fire-safety/pasted-image-20261201081824-b870db6e60.png" alt="Pasted image 20261201081824" size="medium" >}}
	(MEP academy)
	Natural vents or mechanical exhaust systems remove smoke and hot gases from a space.
3.  **Pressurization - Prevent Smoke Entry**
	Air is supplied to a protected area to maintain positive pressure relative to adjacent spaces.
4. **Airflow Control - Direct Smoke Movement**
	Controlled airflow is used to resist smoke backflow through openings

### Occupant Evacuation
Occupant evacuation is the process of moving occupants from a potentially dangerous environment to a place of safety. 

Evacuation safety depends on the interaction between fire development, building characteristics, fire protection systems, and occupant behavior. 

{{< research-image src="/images/research/fire-safety/diagram-3e1792b2ce.svg" alt="Diagram" size="medium" >}}

The evacuation timeline consists of detection time, alarm time, pre-movement time, and movement time. Together, these components determine the Required Safe Egress Time (RSET).

Meanwhile, as a fire develops, environmental conditions become increasingly hazardous. These conditions are evaluated through **tenability criteria**, which include temperature, heat flux, visibility, and toxic gas exposure. 

The time available from fire ignition until the environmental conditions exceed the established tenability criteria is known as the Available Safe Egress Time (ASET).

Fire protection systems, such as sprinklers, smoke exhaust systems, stairwell pressurization, and fire compartmentation, are designed to maintain tenable conditions and increase ASET. Detection and alarm systems, on the other hand, help reduce REST through early detection and notification. 

PyroSim can simulate fire development, environmental conditions, and the response of fire protection systems related to ASET, while Pathfinder is used to simulate occupant behavior and movement related to RSET. 

To achieve safe evacuation, ASET must exceed RSET by an adequate safety margin, allowing occupants to reach a place of safety before environmental conditions become untenable.
