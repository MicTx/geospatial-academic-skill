# Paragraph-Level Design Templates

> Extracted from `../SKILL.md`. Loaded on demand when writing a review paper.

## Part 4: Paragraph-Level Design

### 3.1 Introduction Section - Paragraph Design

**Paragraph 1: Opening Hook (Global Context)**
```
Sentence 1: State the macro trend with data
- "According to the outlook study of demography, global urbanization is projected to continue its upward trajectory over the next three decades..."

Sentence 2-3: Connect to domain-specific problem
- "The significant influx of individuals has accelerated urbanization, posing substantial challenges to urban planning, management, and the pursuit of sustainable urban development."

Sentence 4: Introduce the specific research object
- "During the urbanization process, similar socioeconomic activities tend to congregate in shared urban spaces, thus giving rise to distinct urban functional zones (UFZs)."
```

**Paragraph 2: Problem Elaboration**
```
Sentence 1-2: Explain why current situation is problematic
- "Affected by frequent economic/human activities, cities are constantly evolving, and urban functional zones (UFZs) will change their territory and functions accordingly."

Sentence 3-4: State the need for data/methods
- "As a result, timely and fine-grained UFZ data are urgently required by many applications, such as housing planning, urban transportation planning..."

Sentence 5: Identify the gap
- "However, fine-grained UFZ data covering large spatial areas remain limited, especially in developing countries."
```

**Paragraph 3: Traditional Methods and Their Limitations**
```
Sentence 1: State traditional approach
- "On the one hand, it is convenient to obtain a large amount of remote sensing data, which provides an excellent opportunity for mapping urban land use and land cover (LULC)."

Sentence 2-3: Acknowledge traditional method strengths
- "The continuous progress in deep learning has significantly elevated the accuracy of image interpretation, providing a robust foundation for the automated mapping of UFZs from remote sensing images."

Sentence 4-5: BUT - identify limitation
- "However, remote sensing images usually excel in depicting the physical layout of geographical objects rather than identifying their specific functions related to human activities."
```

**Paragraph 4: New Data Source Opportunity**
```
Sentence 1: Introduce new data source
- "On the other hand, with the rapid advancement of information and communication technology, various smart devices and wireless sensors in cities continuously generate substantial volumes of real-time and reliable geo-related data—in other words, geospatial big data."

Sentence 2-3: Explain what this data offers
- "This kind of data encompasses a variety of sources, such as points of interest (POI), social media data, vehicle trajectories, and mobile phone positioning data."

Sentence 4-5: State the advantage
- "Given the strong correlation between urban functions and human activities, leveraging this emerging geospatial big data becomes instrumental in capturing increasingly intricate urban function patterns and gaining a more profound understanding of UFZs."
```

**Paragraph 5: Remaining Challenge**
```
Sentence 1: Acknowledge integration challenge
- "Nevertheless, multi-source data have different structural forms; thus, unifying the data modes, data attributes, and the spatial scales is the main challenge in terms of fusing multi-source remote sensing and geospatial big data for the fine mapping of UFZs."

Sentence 2: State the review necessity
- "Certainly, it is imperative to assess the advantages and disadvantages of existing studies and present fresh perspectives and insights to guide future UFZ mapping endeavors."
```

**Paragraph 6: Review Objectives (Closing)**
```
Sentence 1: State review action
- "This review systematically scrutinizes the body of literature related to UFZ mapping employing remote sensing and geospatial big data, encapsulating a comprehensive analysis of the challenges encountered in the existing studies."

Sentence 2-4: List specific focuses
- "Recent advancements in this domain are thoroughly examined, focusing on 1) spatial analysis units, 2) representation features derived from multi-source data, and 3) function classification methods."

Sentence 5: Preview discussion
- "This paper concludes by delving into the challenges and potential opportunities inherent in current studies."
```

### 3.2 Conceptual Framework Section - Paragraph Design

**Paragraph 1: Define Key Concept**
```
Sentence 1: Give formal definition
- "UFZs refer to geographical complexes composed of diverse ground objects, which are spatially continuous and non-overlapping within a city."

Sentence 2-3: Explain characteristics
- "Each UFZ exhibits a relatively consistent built environment and human socioeconomic activities, while different UFZs have different built environments and socioeconomic activities."
```

**Paragraph 2: Classification System**
```
Sentence 1: Note existing classification variation
- "Currently, there is no unified system for categorizing UFZs. Different studies have adopted similar but not entirely consistent classification systems."

Sentence 2-3: Present specific example
- "For example, a typical UFZ classification system encompasses commercial zones, industrial zones, residential zones, institutional zones, shantytowns, and public open spaces."

Sentence 4: Cite source
- "It is adapted from the 'Code for the classification of urban and rural land use and planning standards of development land (GB50137)' of China."
```

**Paragraph 3: Key Characteristic 1 - Comprehensiveness**
```
Sentence 1: Name and define
- "Comprehensiveness. This means that UFZs are geographic complexes with a certain built environment or landscape pattern comprising various ground objects."

Sentence 2-3: Explain implications
- "The spatial distributions and arrangements of these ground objects are influenced by human socioeconomic activities and present certain rules."

Sentence 4-5: Connect to method
- "Comprehensiveness clarifies the distribution and arrangement of ground objects inside UFZs, serving as a clue for mapping UFZs."
```

**Paragraph 4: Key Characteristic 2 - Heterogeneity**
```
Sentence 1: Name and define
- "Heterogeneity. First, cities consist of diverse types of UFZs that are spatially distributed in a staggered and uneven manner."

Sentence 2-3: Give example
- "Second, UFZs exhibit significant heterogeneity in their internal composition and structure. For example, residential zones consist of buildings, vegetation, bare soil, and roads."

Sentence 4: Connect to method
- "This characteristic underscores the need for designing features with robust expressive power to effectively discern diverse urban functions."
```

**Paragraph 5: Key Characteristic 3 - Scale-Dependency**
```
Sentence 1: Name and define
- "Scale-dependency. UFZs exhibit considerable variations in size, making them amenable to analysis across multiple scales."

Sentence 2-3: Explain reason
- "This variability stems from the fact that urban functions and ground objects are correlated at different scales, and, thus, multiple scales are appropriate to investigate different granularities of function types."

Sentence 4-5: Give example
- "For instance, a campus UFZ may necessitate analysis at a larger scale, while at a smaller scale, a campus tends to be subdivided into residential, teaching, and even commercial and park areas."
```

### 3.3 Method Review Section - Paragraph Design

**Paragraph 1: Overview/Paradigm Introduction**
```
Sentence 1: State the general purpose
- "The purpose of UFZ mapping is to obtain the delineation of different functional zones and the identification of functional types within a city."

Sentence 2-3: Describe the outcome
- "It is a region-based mapping result where each region typically represents a functional zone. These regions are spatially continuous and non-overlapping."

Sentence 4: Introduce the framework
- "The observation of existing studies reveals that prevalent methods for UFZ mapping generally hinge on three pivotal processes: 1) mapping unit generation, 2) feature representation, and 3) function classification."

Sentence 5: Explain each briefly
- "Similar socioeconomic activities tend to aggregate within specific spatial extents in urban areas, forming UFZs. As a result, mapping unit generation aims to spatially generate the UFZ boundary extent."
```

**Paragraph 2: Data Source Introduction**
```
Sentence 1-2: Start with one data type
- "Remote sensing images offer the most immediate representation of ground surfaces, presenting unique opportunities for the quantitative analysis and dynamic monitoring of cities."

Sentence 3-4: Connect to conceptual characteristics
- "The comprehensiveness of UFZs implies a specific built environment, such as the distinct two-dimensional (2D) and three-dimensional (3D) spatial structure of ground objects, the particular spatiotemporal feature of night lights, and the specific spectral and polarization features of ground objects."

Sentence 5: State what can be captured
- "Fortunately, this information can be captured using present-day remote sensing data, including high- and medium-resolution multispectral images, multi-angle images, night light images, SAR images, etc."
```

**Paragraph 3: Specific Data Type (Table Introduction)**
```
Sentence 1: Name the data type
- "(1) High resolution remote sensing images."

Sentence 2-3: Describe characteristics
- "This is the most frequently used type of data for UFZ mapping, comprising satellite or aerial images with spatial resolutions ranging from meters to sub-meters."

Sentence 4-5: State advantages
- "These images offer detailed views of urban surfaces in a single temporal phase, enabling a closer look at object boundaries and spatial structures that reflect the built environment of cities."

Sentence 6-7: State limitations
- "However, their relatively low spectral and temporal resolutions limit their capacity to extract specific information about object categories and changes."

Sentence 8: Conclude with importance
- "Nonetheless, their high spatial resolution provides a clear analysis of the spatial structure of ground objects, making them the most essential data source for UFZ mapping."
```

### 3.4 Discussion Section - Paragraph Design

**Paragraph 1: Challenge Summary**
```
Sentence 1: State that challenges exist
- "The above three characteristics are the key issues in analyzing UFZs, rendering UFZ mapping more intricate compared with object recognition and analysis in the field of remote sensing and geospatial big data."

Sentence 2: Connect to needs
- "Consequently, they necessitate careful consideration and resolution in the context of UFZ mapping."
```

**Paragraph 2: Specific Challenge 1**
```
Sentence 1: Name the challenge
- "Generating UFZ units serves as both the prerequisite and a major challenge in UFZ mapping, especially in highly dense urbanized environments."

Sentence 2-3: Explain why
- "UFZs, characterized by various shapes, sizes, and multi-scale properties, necessitate mapping units that can accommodate such diversity."

Sentence 4-5: Additional complication
- "Concurrently, contemporary urban planning often integrates multiple functional uses within confined spaces, encompassing residential, commercial, educational, and other purposes."
```

**Paragraph 3: Future Direction**
```
Sentence 1: State future need
- "Meanwhile, future opportunities to these issues and the expansion of functions from 2D to 3D are discussed, in order to formulate an enhanced UFZ mapping framework."
```

---


