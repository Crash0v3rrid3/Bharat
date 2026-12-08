---
doc_id: "b283033288578063a55950bb37f76aaecb01fc188f1ebbad86cfc636fee2b055"
document_title: "AERB Safety Guide No. AERB/NF/SG/S-3: Extreme Values of Meteorological Parameters"
document_type: "Guideline"
document_jurisdiction: "Central"
issuing_authority: "Atomic Energy Regulatory Board (AERB), Government of India"
issue_date: "2008-05-01"
source: "https://huggingface.co/datasets/KanoonGPT/indian-legal-documents/tree/2076bfec32606be71d5d86d5964678b9ee5fac9a"
source_license: "Apache-2.0 (compilation)"
text_sha256: "2bb69dfb5ad273e4315764a586116d51873f5683a17c9bea3b5fd5dc5672336f"
verification: "unverified_source_transcription"
---

# AERB Safety Guide No. AERB/NF/SG/S-3: Extreme Values of Meteorological Parameters

==> picture [486 x 285] intentionally omitted <==
----- Start of picture text -----
GUIDE NO. AERB/NF/SG/S-3 GOVERNMENT OF INDIA AERB SAFETY GUIDE GUIDE NO. AERB/NF/SG/S-3 ----- End of picture text -----
EXTREME VALUES OF METEOROLOGICAL PARAMETERS
==> picture [486 x 103] intentionally omitted <==
----- Start of picture text -----
ATOMIC ENERGY REGULATORY BOARD ----- End of picture text -----
AERB SAFETY GUIDE NO. AERB/NF/SG/S-3
EXTREME VALUES OF METEOROLOGICAL PARAMETERS
Atomic Energy Regulatory Board Mumbai-400 094 India
May 2008
Price
Orders for this guide should be addressed to:
The Administrative Officer Atomic Energy Regulatory Board Niyamak Bhavan Anushaktinagar Mumbai-400 094 India
FOREWORD
Activities concerning establishment and utilisation of nuclear facilities and use of radioactive sources are to be carried out in India in accordance with the provisions of the Atomic Energy Act 1962. In pursuance of the objective of ensuring safety of members of the public and occupational workers, as well as protection of the environment, the Atomic Energy Regulatory Board (AERB) has been entrusted with the responsibility of laying down safety standards and enforcing rules and regulations for such activities. The Board has, therefore, undertaken a programme of developing safety standards, safety codes and related guides and manuals for the purpose. While some of these documents cover aspects such as siting, design, construction, operation, quality assurance and decommissioning of nuclear and radiation facilities, other documents cover regulatory aspects of these facilities.
Safety codes and safety standards are formulated on the basis of nationally and internationally accepted safety criteria for design, construction and operation of specific equipment, structures, systems and components of nuclear and radiation facilities. Safety codes establish the safety objectives and set requirements that shall be fulfilled to provide adequate assurance for safety. Safety guides elaborate various requirements and furnish approaches for their implementation. Safety manuals deal with specific topics and contain detailed scientific and technical information on the subject. These documents are prepared by experts in the relevant fields and are extensively reviewed by advisory committees of the Board before they are published. The documents are revised when necessary, in the light of experience and feedback from users as well as new developments in the field.
The code of practice on Safety in Nuclear Power Plant Siting (AERB/SC/S) states the requirements to be met during siting of Nuclear Power Plants in India. This safety guide provides guidance for finding extreme values of meteorological parameters and outlines the methodology and procedures for carrying out analysis as applicable for implementing the relevant parts of the code. In drafting this guide the relevant documents developed by the International Atomic Energy Agency (IAEA) under the Nuclear Safety Standards (NUSS) programme, especially the Safety Guide on Extreme Meteorological Events in Nuclear Power Plant Siting, (50-SG-S11A, 1981) have been referred for implementing relevant sections.
Consistent with the accepted practice, ‘shall’ and ‘should’ are used in the guide to distinguish between a firm requirement, and a desirable option respectively. Appendix is an integral part of the document, whereas annexure and references are included to provide information that might be helpful to the user. Approaches for implementation different to those set out in the guide may be acceptable, if they provide comparable assurance against undue risk to the health and safety of the occupational workers and the general public, and protection of the environment.
i
This guide applies only for facilities built after the issue of the document. However during periodic safety review a review for applicability of current standards for existing facilities would be performed.
For aspects not covered in this safety guide applicable national and international standards, codes and guides, acceptable to AERB should be followed. Non-radiological aspects such as environmental protection and industrial safety are not explicitly considered in this guide. Industrial safety is to be ensured through compliance with the applicable provisions of the Factories Act, 1948 and the Atomic Energy (Factories) Rules, 1996.
This guide has been prepared by specialists in the field drawn from the Atomic Energy Regulatory Board, Bhabha Atomic Research Centre, Nuclear Power Corporation of India and other consultants. It has been reviewed by the relevant AERB Advisory Committee on Codes and Guides and the Advisory Committee on Nuclear Safety.
AERB wishes to thank all individuals and organisations who have prepared and reviewed the draft and helped in its finalisation. The list of persons, who have participated in this task, along with their affiliations, is included for information.
(S.K. Sharma) Chairman, AERB
ii
CONTENTS
FOREWORD.............................................................................................
i
1. DESIGN BASIS METEOROLOGICAL PARAMETERS..............
1
1.1 Introduction..................................................................
1
1.2 Objective......................................................................
2
1.3 Scope............................................................................
2
2. EXTREME VALUE METHODOLOGY........................................
3
2.1 Introduction..................................................................
3
2.2 Estimation of Extreme Value..........................................
3
2.3 Mean Recurrence Interval............................................
3
2.4 Data Needs...................................................................
4
2.5 Selection of Appropriate Probability Distribution........
5
2.6 Generation of Distribution Parameters..........................
6
3. DATABASE...............................................................................
8
3.1 General..........................................................................
8
3.2 Wind Speed..................................................................
8
3.3 Rainfall..........................................................................
9
3.4 Air Temperature............................................................
10
3.5 Atmospheric Pressure..................................................
10
APPENDIX-I: METHODOLOGY FOR CALCULATION OF
EXTREME VALUE PARAMETERS............................
12
ANNEXURE-A: EXAMPLE OF APPLICATION OF VARIOUS
EXTREME VALUE TECHNIQUES..............................
21
REFERENCES......................................................................................
32
LIST OF PARTICIPANTS..........................................................................
34
COMMITTEE TO PREPARE GUIDES AND MANUALS FOR
SAFETY IN NUCLEAR POWER PLANT SITING (CPSGS).................
34
ADVISORY COMMITTEE FOR REGULATORY DOCUMENTS
ON SAFETY IN NUCLEAR POWER PLANT SITING (ACRDS)........
35
ADVISORY COMMITTEE ON NUCLEAR SAFETY (ACNS)..............
36
PROVISIONAL LIST OF SAFETY GUIDES UNDER SITING CODE..
37
1. DESIGN BASIS METEOROLOGICAL PARAMETERS
1.1 Introduction
Meteorological parameters like wind speed, rainfall intensity as well as total rainfall, storms, cyclones, maximum and minimum temperature play a major role in the design of the nuclear facilities (NFs) from the safety view point [1,2,3,4]. This guide aims to establish a methodology for derivation of extreme values of meteorological parameters (viz. wind speed, rainfall, temperature etc.). Rainfall forms an important input to other processes like estimation of maximum water level at the proposed site whereas wind speed is necessary to study structural safety particularly of tall structures like cooling towers, stacks, transmission line towers etc. These meteorological parameters are beyond human control. Structural safety requires that structures important to safety shall be designed to withstand the extreme values of these parameters likely to occur during the lifetime of the facility [1]. Parameters to be used as design basis should have a very low exceedance probability of occurring during the lifetime of the facility. This is achieved by using the extreme value analysis technique [5, 6, 7, 8]. NF design requires generation of such design basis values of the above parameters.
Lifetime of the NFs is normally about several tens of years. The NFs are to be designed in such a way that they can withstand the occurrence of extreme values of the above parameters during their life time. Due to the statistical nature of the variability of the parameters, the design value of a parameter considered in design should have a mean recurrence interval[1] (MRI) much larger than the life time of the facility. These design basis values of the environmental parameters mentioned above are often evaluated using the extreme value analysis which helps us to estimate a value of the parameter which has a very low probability of exceedance during the lifetime of the plant. This method helps to generate a value of meteorological parameter corresponding to a given MRI, based on the historical data available for these parameters. The probability that the value with the predicted MRI, say ‘T’ years, will exceed at least once in T years is around 63% for large values of MRI. The mean recurrence interval of the design basis value of any parameter is governed by the importance of that parameter to the safety of the plant. Atomic Energy Regulatory Board (AERB) has recommended in its siting code [1] for nuclear power plants, minimum values of MRI for various parameters and the same are given in Table 1.1
1 The mean recurrence interval (MRI) is defined as the mean time between the occurrences of two events that are equal to or greater than a given magnitude.
1
1.2 Objective
The estimation of extreme values of meteorological parameters is an important aspect of the siting and design of a nuclear facility. The aim of this guide is to give various methodologies which can be used to carry out such estimations.
1.3 Scope
Projection of extreme values of environmental parameters likely to be encountered in the future using historically observed data is normally handled by different extreme value statistical methods. The methodology of estimating extreme values along with different approaches utilised in extreme value statistics are described in section 2 along with different extreme value distributions. This section also includes data requirements for the extreme value distributions. In case of nonavailability of site data, alternative choices for the data base are also discussed in this section. The application of these methods to different meteorological parameters of interest is discussed in section 3 giving emphasis to the type of data base for the specific parameters. Methodologies for generating extreme value parameters are given in Appendix I. Worked out examples for data sets using both numerical as well as graphical techniques are given in Annexure-A.
TABLE 1.1: DESIGN BASIS PARAMETERS AND MEAN RECURRENCE INTERVALS[1]
Parameter
Data
Mean Recurrence Interval
Reference
Wind speed
(a) Extreme wind* (b) Severe wind
10000 Years 1000 Years
AERB/SC/S AERB/SC/S
Rainfall
Maximum daily rainfall
1000 Years**
AERB/SC/S
Cyclone pressure
Pressure drop
1000 Years
AERB/SC/S
-
Wind induced missile effect to be considered
-
** For design basis flood
1 For required size of database, see subsection 2.4.4
2
2. EXTREME VALUE METHODOLOGY
2.1
Introduction
Meteorological parameters follow a seasonal cycle and the continuous survey of any meteorological parameter reveals annual extreme values. It is also observed that this extreme value varies randomly from year to year. Purpose of the analysis is to predict a value of the parameter which is not likely to be exceeded during the lifetime of the plant such that the plant can be designed with regard to these parameters to function safely during its lifetime. On account of the randomness of parametric values, it is adequate to predict a value which will have a mean recurrence interval (MRI) of, say, N years. This does not mean that a higher value than this will not occur during any N year period. Confidence levels of the statistically derived value depend on the size of the data as well as the data scatter with respect to fitted probability distribution function. Statistically, one can also find out the probability of non-exceedance of the value in terms of a MRI, which is much higher than the lifetime of the plant. One can prescribe the MRI, which should be used for generating the design basis value of the parameter for a specified degree of risk.
2.2 Estimation of Extreme Value
The general procedure for estimation of extreme value for meteorological parameters comprises of the following steps:
-
(a) Study the representative data set for determination of extreme values and assessment of its quality from the reliability and completeness point of view.
-
(b) Selection of the most appropriate statistical distribution for the data set of extreme values.
-
(c) Processing of the data set to evaluate expected value, standard deviation and other probability distribution parameters for the purpose of derivation of extreme value of meteorological parameter.
2.3 Mean Recurrence Interval
Extreme value analysis is used for estimating value of the parameter having an MRI of N years. Probability that the event having N years MRI will occur in V years is given by the relation [5,14,15,16]
P(XN,V) = 1 - [(1 - 1/N)V]
(2.11)
where P(XN,V) is the probability that a ‘N’ year MRI event ‘XN’ or more will occur during ‘V’ years. Probability that a ‘N’ year event will occur in N years is thus 63.2% for large values of N. Table 2.1 gives the fractional probability of
3
N year event occurring in V years for various values of N and V. Probability that N year event will occur in a year is
P(XN,1) = 1/N
(2.12)
Probability that a N year event will not occur in one year is
P(XN) = 1 - (1/N)
(2.13)
This is the relation of non-exceedance probability and MRI.
2.4 Data Needs
The extreme value methodology has a specific requirement of the data. As the requirement of the extreme value parameters is at the planning stage, choice of observation station is also important. Data requirement is discussed in the following paragraphs:
2.4.1 Type of Data
Since the MRI is given in terms of years, the data used for the extreme value treatment is the annual data. The measurements of the meteorological parameters should be carried out round the clock. This database for a year should be analysed for generating a maximum or minimum value depending on whether extreme maximum or extreme minimum value is needed. For this purpose the referred year need not be calendar year. The beginning date for the yearly time interval for data analysis should be chosen such that the meteorological parameter of interest is not at the peak or valley of the annual cycle. Series of these extreme annual values over a continuous period of number of years makes the data set for the extreme value analysis. This presumes that necessary care is taken in selecting the site of the meteorological data station.
2.4.2 Representative
It is always preferable to have site data. Usually sufficient site data are not available, and consequently recourse is taken to data from nearby meteorological stations. The observation station selected has to represent the site. Though this can be done by comparing the topography, nearness to sea or large water bodies and such other parameters, it is always advisable to collect one year data at the site and compare this data with concurrent data collected at other nearby stations. The station which has a better matching will be the representative station and the data from this station can give more reliable estimates of parameters at the actual site. It may sometimes be seen that the trends of the data collected at site will match with a nearby station. Sometimes there may not be good matching, because of local variation of topography and other features though the trend is matching. In such cases, the representative site data, if corrected by a factor, will give a better matching. In such cases the representative site data should be appropriately modified using this correction factor before use.
4
2.4.3 Site Data
The collection of site data should continue during the lifetime of the plant including during decommissioning and safe storage, so as to permit possible reassessment of hazards during periodic safety review.
2.4.4 Size of Database
For a better reliability of estimates the amount of data needed should be commensurate with the need of MRI for which the estimates are needed. Normally for a few hundreds of years MRI, a minimum of 30 year data should be used. For higher MRIs, database of around 100 years is ideal. However, as such extensive database is normally not available, even 50 year database, if available, can be used for 1000 year MRI [1].
2.4.5 Missing Data
In an extensive database, some data for interim periods in the overall time span may not be available. For conservatism, it may be assumed that the missing values of the parameter were the highest observed during the entire period of data set in case of maximum extreme and lowest for minimum of the extreme. The ranking of the data should be done treating this period of observation as a part of the data set. The values corresponding to these observations are not to be plotted. The values of the extreme so derived will give a conservative estimate of the parameter for the required design basis MRI.
2.4.6 Quality Assurance Programme
A quality assurance programme should be established and implemented to cover those items, services and processes affecting safety. The quality assurance programme should be implemented so as to ensure that data collection, data processing, field and laboratory work, studies, evaluations and analyses, and all other activities necessary to achieve the objectives of this safety guide are correctly performed.
2.5 Selection of Appropriate Probability Distribution
2.5.1 Probability Distributions
The observed values of a parameter may follow any of the statistical distributions. However, the extreme value will normally be falling at the tail part of the particular distribution which the parameter will be following. In most of the statistical distributions individually followed by the meteorological parameters of interest, the extreme values of the parameters generally follow one of the following types of distributions
-
(i) Fisher-Tippett Type I which is also known as Gumbel distribution [9,10,11]
5
(ii) Fisher-Tippett Type II distribution (modification of this is known as Frechet distribution)[12]
Gumbel distribution or Frechet distribution is applicable for parameters having no upper bound value. Frechet distribution can be transformed to Gumbel distribution through logarithmic transformation of variable viz. using the natural logarithm of the actual variable as variable for Frechet distribution. Detailed equations are provided in Appendix-I of the guide.
2.5.2 Method of Selection
For selection of the appropriate distribution, the values of the variable (i.e., extreme values of meteorological parameter) are plotted on a special plotting paper. A Fisher-Tippet distribution results in a straight line when plotted on this paper. The transformed variable as described in earlier paragraph should also be plotted to check for Fisher-Tippet type II fit. The selection of distribution should be made after comparison of the extent of fit of the data set.
2.6 Generation of Distribution Parameters
Evaluation of the moments of the selection distribution can be carried out using the database of annual extreme meteorological parameter. Graphical method using least square fit as well as numerical method using order statistics approach may be used to evaluate the parameters of distribution. Numerical technique provides better accuracy. From distribution parameters, MRI for a particular extreme value of a meteorological parameter and associated confidence limit may be derived.
Details of both graphical approach and numerical technique are provided in Annexure-A.
6
TABLE 2.1: PROBABILITY THAT AN EVENT EQUAL TO OR MORE SEVERE IN MAGNITUDE THAN THE N-YEAR EVENT WILL OCCUR IN V YEARS [2]
Number of Years V
Mean Recurrence Interval N
Mean Recurrence Interval N
Mean Recurrence Interval N
Mean Recurrence Interval N
Mean Recurrence Interval N
Mean Recurrence Interval N
Mean Recurrence Interval N
Mean Recurrence Interval N
Mean Recurrence Interval N
Mean Recurrence Interval N
Mean Recurrence Interval N
Mean Recurrence Interval N
2
5
10
20
50
100
200
500
1000
2000
5000
10000
2 5 10 20 50 100 200 500 1000 2000 5000 10000
0.750 0.969 0.999 - - - - - - - -
0.360 0.672 0.893 0.988 - - - - - - - -
0.190 0.409 0.651 0.878 0.995 0.999 - - - - - -
0.097 0.226 0.401 0.641 0.923 0.994 0.999 - - - - -
0.040 0.096 0.183 0.332 0.636 0.867 0.982 0.999 - - - -
0.020 0.049 0.096 0.182 0.395 0.634 0.866 0.993 0.999 - - -
0.010 0.025 0.049 0.095 0.222 0.394 0.633 0.918 0.993 0.999 - -
0.004 0.010 0.020 0.039 0.095 0.181 0.330 0.632 0.865 0.982 0.999 -
0.002 0.005 0.010 0.020 0.049 0.095 0.181 0.394 0.632 0.865 0.993 0.999
0.001 0.002 0.005 0.010 0.025 0.049 0.095 0.221 0.394 0.632 0.918 0.993
0.000 0.001 0.002 0.004 0.010 0.020 0.039 0.095 0.181 0.330 0.632 0.865
0.000 0.000 0.001 0.002 0.005 0.010 0.020 0.049 0.095 0.181 0.393 0.632
Note: An N-year event is an event which has a mean recurrence interval (MRI) of N years.
3. DATABASE
3.1 General
Extreme value methodology and data needed for extreme value analysis have been discussed in Section 2 together with the requirement of the quality and quantity of data. The details of the database corresponding to each parameter of interest will be discussed in the following sections.
3.2 Wind Speed
Wind data are required during the design stage for assessing the stability of the structures. Wind loading is of two types: Static loading and Dynamic loading. Static loading implies a wind pressure due to steady wind speed. Dynamic loading is especially needed in design of tall structures like cooling towers, transmission towers, communication towers, stack etc., where the height of the structure is more than five times the smallest dimension of the structure or buildings and closed structures whose natural frequency in the first mode is less than 1 Hz. They require investigation of dynamic effects of wind like wind induced oscillations including gust. A majority of structures in practice do not suffer wind induced oscillations and do not require to be examined for the dynamic effects of wind.
Requirement of the averaging period of the wind data for both these aspects is different as per IS:875 [4]. For dynamic loading calculations by Gust Effectiveness Factor method, hourly wind speed is required while for static loading where wind pressure calculations are used, three seconds averaging period wind data is essential.
3.2.1 Normalisation of Wind Data
3.2.1.1 Averaging Time
Wind data normally collected at existing meteorological stations of India Meteorological Department (IMD), which may be the main source of past data for a virgin site is of one hour average for continuous monitoring stations. If one has one hour average data then this data can be converted to shorter averaging time data using the modification factor which has been arrived at from statistical studies of the observed data. A graph giving the ratio of the short averaging period data to one hour average data against the averaging period is given in figure 3.1 [17]. Using this graph one can generate the data corresponding to required averaging period.
3.2.1.2 Standard Height
Data are some times available from different measurement heights. These data have to be converted to data observed at a standard reference height. This is normally taken as 10 m. However in case of tall structure the data are required
8
3.2.2
3.3
sometimes at higher heights. Vertical profile of wind speed is dependent on the weather category. However, for higher wind speeds i.e. wind speeds more than 6 m/s the weather category is neutral. The profile formulation for neutral weather category can be used. This is given by
U(z1)/U(z2) = (z1/z2)[0.14]
(3.1 )
Where, U(z i) - Wind speed at height zi
Data will be available from nearby meteorological stations of India Meteorological Department (IMD). Some meteorological stations collect wind data twice a day at fixed time. This data is not useful as this may not necessarily record highest wind speed occurring in a day. Only those stations where round the clock data is collected should be chosen for the analysis.
Default Data
In the situation where a proper representative station is not available, recourse is to be taken to the methodology suggested in IS:875 [4]. This gives a map of India showing areas of different wind speeds for a 50 year MRI. The wind speed corresponding to the zone where the site is falling should be taken and should be corrected for the topography, MRI, terrain category, height, structure size using factors k1,k2,k3 given in the code.
Rainfall
Rainfall data needed for design basis is either rainfall intensity i.e. hourly rainfall or daily rainfall. The first type of data are needed for designing the storm water drainage around the site while the other data in more detail are needed for generating design basis flood water level at inland sites which are often situated near a river course or dam [18]. Rainfall data of both the types will be available from IMD stations situated all over India. Hourly rainfall data can be used to generate a 24 hour running average data for the storm.
Although continuous recording raingauge is preferred, in cases where the continuous measurement of rainfall data is not available, measurements carried out over discrete time intervals (i.e. 1 hour etc.) may be made use of to arrive at running average data for any desired duration (e.g. 24 hours, if the point of interest is daily rainfall) [2]. An adjustment factor, which depends on the interval between successive measurements, will have to be applied to the observed sequential data set to arrive at the 24 hour running average rainfall data. These factors could be generated from the site data or in absence of site data, figure 3.2 may be used [26]. When the results of extreme value analyses are reported, a description of the meteorological stations and the geological setting should be included in the report. Any adjustment of data should be presented in conjunction with the results of the analyses.
For analysis of flood water levels during storm conditions, data from one station is not sufficient. It requires the data of isohytal profile of rainfall during
9
the storm over a vast area. This goes to define a storm and this is to be used for generating the design flood water levels by using appropriate methodologies described in AERB siting guide ‘Design Basis Flood for Nuclear Power Plants on Inland Sites’ [18].
3.4 Air Temperature
Data normally needed for the temperature are maximum and minimum temperatures. Daily maximum and minimum temperature data are also available from IMD stations spread all over India. Annual maximum and minimum values of the temperature from the daily maximum and minimum data may be used for analysis.
3.5 Atmospheric Pressure
This data is specifically needed for generating the design basis flood level during the cyclone at coastal sites. Data regarding historical cyclones can be had from IMD. The parameter of interest is not the absolute pressure but the pressure drop at the centre of the cyclone which landfalls at the coastal region. After arriving at the design basis cyclonic depression, one can use it to generate the coastal flood water level using the methodologies described in AERB siting guide ‘Design Basis Flood for Nuclear Power Plants at Coastal Sites’ [19].
==> picture [294 x 201] intentionally omitted <==
----- Start of picture text -----
1.6 1.5 1.4 1.3 1.2 1.1 1.0 1 10 100 1000 10000 Averaging time, t 1h /VVt ----- End of picture text -----
FIGURE 3.1: CONVERSION OF WIND SPEEDS AVERAGED OVER DIFFERENT TIME INTERVALS INTO SPEEED AVERAGED OVER ONE HOUR
Vt: Velocity for averaging time, t sec. V1h: Velocity with averaging time one hour
10
==> picture [279 x 182] intentionally omitted <==
----- Start of picture text -----
1.16 1.14 1.12 1.10 1.08 1.06 1.04 1.02 1.00 0 5 10 15 20 25 30 Number of observational units within the interval Correction factor ----- End of picture text -----
FIGURE 3.2: ADJUSTMENT OF FIXED INTERVAL PRECIPITATION AMOUNTS FOR NUMBER OF OBSERVATIONAL UNITS WITHIN THE INTERVAL [26]
11
APPENDIX-I
METHODOLOGY FOR CALCULATION OF EXTREME VALUE PARAMETERS
I.1 Probability Distributions
I.1.1 Gumbel Distribution
Fisher-Tippet Type I distribution is generally known as Gumbel distribution. The data set which is used for this distribution is of the extreme or the highest value observed during a year. If x is the parameter value from such a set, probability P(x) that the value x will not be exceeded is given by
P(x) = exp [- exp {-(x -a)/b}]
I (1)
Whereaandbare the location and scale parameters respectively.
Replacing
Y = (x-a)/b
I (2)
Where Y is the reduced variate in non-dimensional form
Y = (x -a)/b= - ln [- ln P(x)]
I (3)
I.1.2
Fisher-Tippett Type II Distribution
Fisher-Tippett distribution also requires a data set similar to one for Gumbel
Distribution. Probability that the value x will not be exceeded is given by
P(x) = exp [-{(x -a)/b}(-g)]
I (4)
Whereaandbare location and scale parameters respectively and
gis the
shape parameter.
I.1.3
Frechet Distribution
For a special case where value of location parameterais zero the above
distribution reduces to
P(x) = exp [- (x/b)(-g)]
I (5)
Wherebandgare scale and shape parameters respectively.
Replacing
Y = [g] ln(x/b)
I (6)
Where Y is the reduced variate
12
Y = [g ] ln (x/ b ) = - ln [- ln P(x)] I (7)
Frechet distribution can be transformed to Gumbel distribution through logarithmic transformation viz. using the natural logarithm of the actual variable as the variable for the transformed Gumbel distribution. Under this transformation
XG=
ln XF
I (8)
aG=
lnbF
I (9)
bG=
1/gF
I (10)
Where XG, a G, b G are the variable and parameters of the transformed Gumbel distribution and XF, b F and [g] F[are the variable and parameters of the original] Frechet distribution.
The methodology for calculation of extreme value parameters using these probability distributions can be broadly classified in to two namely i) graphical method and ii) numerical method. The details of these methodologies are covered in subsequent sections.
I.2 Graphical Method
I.2.1
The data of annual extremes of a parameter are arranged in an increasing order of magnitude and ranking is given as 1,2,3...N to individual values for available N year data set. The non-exceedance probability for each data xi of rank ‘i’ is then assigned using the relation
P(xi) = i /(N + 1) I (11)
Value of reduced variate, Yi, corresponding to assigned non-exceedance probability value for each reading, xi, should be generated using the relationship for Gumbel distribution
Yi = - ln [-ln P (xi)] = (x - a )/ b I (12)
Values of the variable x i are plotted on ‘Y’ axis against the corresponding generated value of reduced variate on x-axis.
A linear regression using least square method should be done to generate slope and using this graph, values of distribution parameters can be generated from the relation
==> picture [304 x 45] intentionally omitted <==
Knowing this, one can find the value of distribution parameter a and b.
13
I.2.2 For finding out the value of the parameter for a desired MRI of NR years, the following procedure should be followed.
-
(i) Find out the value of the non-exceedance probability i.e the probability that an NR year MRI event will not occur in one year corresponding to a given MRI using the equation I(15)
-
(ii) Calculate the corresponding reduced variate value using the equation I(12).
-
(iii) Find out the value of the parameter corresponding to this reduced variate either from the equation I(13) or from the graph.
P = 1-1/ NR I (15)
The reduced variate scale can be converted to probability scale using the relation
P = exp [- {exp - (Y)}] I (16)
Where P is the non-exceedance probability and Y is the reduced variate.
This scale can also be converted to MRI scale using the relation
NR = 1 /(1-P) I (17)
Where NR is the MRI for the non-exceedance probability value P.
I.2.3 If one has to use Frechet distribution fitting, the logarithmic transformation shall be used to convert it to equivalent Gumbel distribution i.e. plot values of ‘loge x’ against the reduced variate and the values of the Frechet distribution parameter can be generated from the distribution parameter of the resulting Gumbel distribution using the relations given in equations I(8), I(9) and I(10) in subsection I.1.3.
Method of Moments [20], Method of Maximum Likelihood [20], Method of Maximum Entropy [21,22], Method of Probability Weighted Moments [23] are some of the methods available for arriving at the values of a, location parameter and b, scale parameter[24]. Use of any one of the methods is acceptable.
I.2.4 A typical example is given in Annexure A.
I.3 Numerical Method
Lieblein Technique [14, 15, 24]:
Having satisfied that a particular distribution can be fitted to the data points by using a probability graph paper, the values of the distribution parameter a and b can be obtained more accurately by order statistics approach: The Lieblein Technique [14].
14
The necessary steps are given below:
-
I.3.1 Evaluation of Estimator for Gumbel (Fisher-Tippett Type-I)
-
(i) Use the original unranked chronologically arranged set of values XR (R =1,2,......N)
-
(ii) Divide the data set into k subgroups of m elements each. If N is not a multiple of m there will remain some data. Let there be m’ remainder data such that (k.m) + m’ = N. The first set of elements (k.m) is called the main subgroup.
Example:
Let N =15, then following possibility may be considered.
Main subgroup
Remaining subgroup
k = 3, m = 5
m’ = 0
k = 3, m = 4
m’ = 3
-
(iii) From table I.3.1, find the combination of N, k, m and m’ which gives the maximum efficiency E. Obtain the proportionality factors
t = k.m/N
t’= m’/N
The efficiency E is the main parameter which expresses the degree of optimisation of the partition and degree of minimisation of variance. It depends upon the choice of k.
-
(iv) Arrange the main subgroup into a matrix Yij of order k x m. The matrix of main subgroup having 15 elements with k = 3, m = 5 has the following form
m
=
1
2
3
4
5
k
1
=
Y11
Y12
Y13
Y14
Y15
2
=
Y21
Y22
Y23
Y24
Y25
3
=
Y31
Y32
Y33
Y34
Y35
(v) Arrange the elements in each individual row in ascending order and form another matrix Xij. Each element of rearranged matrix should satisfy the criterion,
(Xij < = Xij+1: j =1, 2, 3,...... m-1; i = 1, 2, 3,....k)
15
For the above main sub-group of 15 elements, the rearranged matrix will have the following form,
m
=
1
2
3
4
5
k
1
=
X11
X12
X13
X14
X15
2
=
X21
X22
X23
X24
X25
3
=
X31
X32
X33
X34
X35
X11
£X12
, X12
£X13
,..........
£.X15
X21
£X22
, X22
£X23
,..........
£.X25
X31
£X32
, X32
£X33
,..........
£.X35
In the rearranged matrix the magnitude of elements in each row is same but their position in each assigned individual row alters depending upon their magnitudes.
(vi) For each column of this rearranged matrix, find the sums
==> picture [127 x 35] intentionally omitted <==
S1 = X11 + X21 + X31 S2 = X12 + X22 + X32... S5 = X15 + X25 + X35
(vii) Using the table I.3.2 obtain the weights ami and bmi.
(viii) Obtain the distribution parameters as follows
==> picture [69 x 57] intentionally omitted <==
(ix) If m' ¹ 0 i.e., the remainder group exists, Follow the steps (i) to (viii) with k = 1, m = m' and obtain a ''G and b ''G and evaluate
"
16
-
(x) a G = t a 'G + t' a "G b G = t b 'G + t' b "G
-
(xi) If m' = 0 set a 'G = a G and b 'G = b G
-
(xii) Now that a G and b G are evaluated, it is possible to evaluate the probability according to the Gumbel (Fisher-Tippett Type I) distribution for a specified value of the variate XG or of the reduced variate
-
YG = (XG - a G) / b G
-
PG (YG) = exp [- exp (-YG)]
-
(vi) Obtain the mean recurrence interval using Eq. I(17)
-
I.3.2 Evaluation of Estimators for Frechet Distribution
-
(i) Make initial transformation of each element of the extreme value data set by taking natural logarithm, i.e. for a data set X1, X2........XN, find ln X1, ln X2.....ln XN to get the transformed data set.
-
(ii) Apply steps (i) to (xi) as given in I.3.1 to obtain a G and b G for the transformed data set.
-
(iii) Evaluate
-
b F = exp (a G ) g F = 1/ b G
-
I.3.3 Evaluation of Variance, Efficiency and Standard Deviation
-
(i) Evaluate the proportionality factors q = t[2] /k
-
q' = (t')[2]
-
(ii) Evaluate the variance, Var Var (XG) = q Q m + q' Q m’
-
Where Qm and Qm’ are defined by following general form Qn = (An YG2 + Bn YG +Cn) b G2
and An, Bn, Cn are given in Table I.3.3.
-
(iii) All variances may be related to a theoretically specified lower bound known as the Cramer Rao Lower Bound, QLB [2]
17
QLB = Q0 /N
Where Q0 = (0.60793 YG2 + 0.51404 YG + 1.10566) b G2
(iv) Determine standard deviation s G and efficiency E, as given below
s G = [Var (XG)]1/2 and
E = QLB / Var (XG)
The standard deviation s G may now be plotted for each XG on extreme probability paper to obtain the shape of their confidence limit.
Then, if the sampling distribution of XG is approximately normal.
-
(1) The XG ± 1 s G confidence interval will represent the limits within which the 68.27% of the events having a particular MRI will fall.
And for the maximum analysis case
-
(2) The XG +1 s G upper confidence limit will represent the value which will not be exceeded by 84.13% of the events having a particular MRI.
-
(3) The XG+ 2 s G upper confidence limit will represent the value which will not be exceeded by 97.72% of the events having a particular MRI.
-
(4) The XG+ 3 s G upper confidence limit will represent the value which will not be exceeded by 99.87% of the events having a particular MRI.
For the Frechet distribution the confidence band width of 1 s can be evaluated for each YF, using equation valid for Gumbel distribution
-
(XG ± 1 s ) = a G + b G (YG ± 1 s )
Now that XG must be transformed back to actual XF value.
XF = exp (XG) and YG = YF
Obtaining,
-
(XF + 1 s ) = exp [a G + b G (YF + 1 s )]
It may be noted that in the case of Gumbel distribution, the upper and lower confidence limits are equidistant from the MRI value. However, in the case of Frechet distribution, these limits are not equidistant, because it is the logarithm of confidence limits that are equidistant from the natural logarithm of MRI value.
18
TABLE I.3.1: GROUPING PROCEDURE FOR MAXIMUM EFFICIENCY [2]
Sample Size N
Partition (k)(m) + m’
Efficiency for P(x) = 0.01 (Probability that the variate will be exceeded)
Sample Size N
Partition (k)(m) + m’
Efficiency for P(x) = 0.01 (Probability that the variate will be exceeded)
1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25
--- (1)(2)+0 (1)(3)+0 (1)(4)+0 (1)(5)+0 (1)(6)+0 (1)(4)+3 (2)(4)+0 (1)(6)+3 (2)(5)+0 (1)(6)+5 (2)(6)+0 (2)(5)+3 (2)(5)+4 (3)(5)+0 (2)(6)+4 (2)(6)+5 (3)(6)+0 (3)(5)+4 (4)(5)+0 (3)(6)+3 (3)(6)+4 (3)(6)+5 (4)(6)+0 (5)(5)+0
--- 0.540 0.687 0.759 0.803 0.832 0.727 0.759 0.777 0.803 0.819 0.832 0.773 0.791 0.803 0.813 0.823 0.832 0.793 0.803 0.808 0.818 0.826 0.832 0.803
26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50
(4)(6)+2 (4)(6)+3 (4)(6)+4 (4)(6)+5 (5)(6)+0 (5)(5)+6 (5)(6)+2 (5)(6)+3 (5)(6)+4 (5)(6)+5 (6)(6)+0 (7)(5)+2 (6)(6)+2 (6)(6)+3 (6)(6)+4 (6)(6)+5 (7)(6)+0 (8)(5)+3 (7)(6)+2 (7)(6)+3 (7)(6)+4 (7)(6)+5 (8)(6)+0 (9)(5)+4 (8)(6)+2
0.799 0.813 0.819 0.827 0.832 0.808 0.805 0.816 0.823 0.828 0.832 0.782 0.809 0.819 0.824 0.829 0.832 0.793 0.812 0.821 0.825 0.828 0.832 0.799 0.814
19
TABLE I.3.2: WEIGHTS ami AND bmi FOR CALCULATION OF DISTRIBUTION PARAMETERS CORRESPONDING TO DIFFERENT GROUP SIZES [2]
ami / bmi
i
i
i
i
i
i
1
2
3
4
5
6
a2i a3i a4i a5i a6i b2i b3i b4i b5i b6i
0.916373 0.656320 0.510998 0.418934 0.355450 - 0.721348 - 0.630541 - 0.558619 - 0.503127 - 0.459273
0.083627 0.255714 0.263943 0.246282 0.225488 0.721348 0.255816 0.085903 0.006534 - 0.035992
- 0.087966 0.153680 0.167609 0.165620 - 0.374725 0.223919 0.130455 0.073199
- - 0.071380 0.108824 0.121054 - - 0.248797 0.181656 0.126724
- - - 0.058350 0.083522 - - - 0.184483 0.149534
- - - - 0.048867 - - - - 0.145807
TABLE I.3.3: VARIANCE DETERMINATORS FOR Qn (Where n = m or m’ ) [2]
n
An
Bn
Cn
2 3 4 5 6
0.71186 0.34472 0.22528 0.16665 0.13196
- 0.12864 0.04954 0.06938 0.06798 0.06275
0.65955 0.40286 0.29346 0.23140 0.19117
20
ANNEXURE-A
EXAMPLE OF APPLICATION OF VARIOUS EXTREME VALUE TECHNIQUES
A.1 Generation of Wind Speed Data Set
Hourly and 5 minute averaged extreme wind speed data observed at a typical site for the period 1969-1997 have been used to demonstrate the application of various extreme value techniques. These data are listed in Table A-1 for the above averaging times and different heights of measurements. 3 secondsaveraged extreme data are computed using the relation
(V3s /V1h) = 1.52 (read from the graph Fig. 3.1)
In this illustration, extreme wind speed data set of 29 elements is used. Cols. (i) to (v) give the data in original time sequence. Cols.(vi) to (viii) give the extreme data computed for standard 10 m height and different averaging periods. Partitioning of data is shown in Cols.(ix) to (xii). Cols.(xiii), (xiv) and (xv) give the ranking order, ranked data and probability plotting positions on Gumbel type extreme probability paper.
A.2 Evaluations of Estimators Using Lieblein Technique
(Data of 3s i.e., column viii of Table A1 is used.)
-
A.2.1 Partitioning of Data: Partition the original data set of 29 elements into k = 4 sub-groups and m = 6 elements called main sub-group and the remainder group i.e. k = 1 and m = 5 elements for maximum efficiency as given in Table I.3.1.
-
A.2.2 Plotting the Data: Rank the data in increasing order of magnitude and calculate Probability Plotting Positions as given in Cols. (xiii), (xiv) and (xv).
A.2.3 Calculation of Estimators
(i) Calculate proportionality factors:
t = km/N = 4 x 6/29
=
0.8276
t' = m'/N = 5/29
=
0.1724
q = (t)2/k
=
0.1712
q' = (t')2
=
0.0297
21
(ii) Arrange the extreme values in 4 x 6 matrix xji (see col. xi)
J
i = 1
i = 2
i = 3
i = 4
i = 5
i = 6
1
73.0
59.7
70.4
58.7
68.2
55.9
2
59.7
69.3
67.2
70.4
70.4
65.1
3
80.0
80.0
76.8
68.4
95.9
64.5
4
82.8
59.6
57.2
57.9
42.9
53.4
(iii) Arrange the elements of each row in ascending order (see col. xii Table A.I) and form another matrix xij for main sub-group as follows:
I
j = 1
j = 2
j = 3
j = 4
j = 5
j = 6
1
55.9
58.7
59.7
68.2
70.4
73.0
2
59.7
65.1
67.2
69.3
70.4
70.4
3
64.5
68.4
76.8
80.0
80.0
95.9
4
42.9
53.4
57.2
57.9
59.6
82.8
(iv) Form the sums of rearranged matrix in step (iii) for each column: k i.e. Sj =[∑] j =1 Xij (i = 1, 2, …6) (v) For the remainder group (m = 0) we have k = 1 and m' = 5. (vi) Thus Si and S['] i for the main group and remainder group are as follows:
Main sub-group
S1
=
55.9
+
59.7
+
64.5
+
42.9
=
223.0
S2
=
58.7
+
65.1
+
68.4
+
53.4
=
245.6
S3
=
59.7
+
67.2
+
76.8
+
57.2
=
260.9
S4
=
68.2
+
69.3
+
80.0
+
57.9
=
275.4
S5
=
70.4
+
70.4
+
80.0
+
59,6
=
280.4
S6
=
73.0
+
70.4
+
95.9
+
82.8
=
322.1
22
Remainder sub-group
S1’
=
46.1
S2’
=
47.7
S3’
=
50.2
S4’
=
57.5
S5’
=
72.8
(vii) Using Table I.3.2, obtain the weights a mi[,] bmi (m = 6 and I = 1, 2,..6)
i = 1
i = 2
i = 3
i = 4
I = 5
i = 6
(a6i)
0.355450
0.225488
0.165620
0.121054
0.083522
0.048867
(b6i)
- 0.459273
- 0.035992
- 0.073199
0.126724
0.149534
0.145807
And calculate for the main group the following:
==> picture [157 x 27] intentionally omitted <==
==> picture [156 x 27] intentionally omitted <==
(viii) Using Table I.3.2, obtain the weights a m'i and bm'i, m' = 5, I = 1, 2…5 for remainder group
i = 1
i = 2
i = 3
i = 4
i = 5
(a5i)
0.418934
0.246282
0.167609
0.108824
0.058350
(b5i)
- 0.503127
0.006534
0.130455
0.181656
0.184483
And calculate for the remainder group the following:
==> picture [162 x 110] intentionally omitted <==
23
-
A.2.4 Evaluation of variance, Standard Deviation and Efficiency
Using calculated values of q = 0.1712 and q' = 0.0297 [refer I.3.3 (i)] and the procedure outlined in I.3.3(ii), I.3.3(iii) and I.3.3 (iv), the variance, standard deviation and efficiency can be calculated. These are shown in Table A-2.
-
A.2.5 Plots for Frechet and Gumbell distribution as obtained by Lieblein Technique for this exercise are given in Fig.A1 and A2 while the least square fit (Graphical Method) for Gumbel distribution is given in Fig. A3.
A.3 Comparison of Expected Extreme Wind Speeds Using Different Techniques
Expected 3s-extreme wind speeds for the MRI 50 years, 100 years and 1000 years were evaluated using 29 years 3s-averaged wind speed data computed from hourly extreme wind data standardised to 10 m height and the following techniques for extreme value analysis:
-
(i) Lieblein technique for Gumbel type distribution (see Fig.A1)
-
(ii) Lieblein technique for Frechet type distribution (see Fig.A2)
-
(iii) Least square method for Gumbel type distribution (see Fig.A3)
-
(iv) IS code 875 (4) methodology using basic wind speed maps.
Table A-3 gives the comparison of expected extreme wind speed (kmphr) values and 1 s values for the MRI 50 y, 100 y and 1000 y.
24
TABLE A-1: TABULATION OF EXTREME WIND DATA SET
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1B
TABLE 1B
TABLE 1B
TABLE 1B
TABLE 1C
TABLE 1C
TABLE 1C
TABLE 1C
Original Time Sequence & Extreme Wind Data and Standardised Data
Partitioning of Data for Gumbel Type Distribution Using Lieblein Technique
Data for Plotting on Extreme Probability Paper
Year
Time Sequ- ence
Extreme Wind Data xr(km/h) observed At height h(m) for averaging time
Calculated Extreme Wind Data xr(km/h) at standard height of 10 m for the averaging time
Data (col. viii) partitioned for maximum efficiency (Table I.2.1) k = 4, m = 6 & m’ = 5 and ranked within subgroups J = 1, 2..k (= 4) I = 1, 2..m (= 6) xjiXij
Data arranged in ascending order Ranking Ranked Probability Reduced Order Data XM Plotting Variate M (M=1,2... Position YG= -In-..N = 29) f(M) = M/ In(f(M)) (N+1) (N = 29)
h(m)
1 hr.
5 min
1 hr.
5 min
3 sec.
(i)
(ii)
(iii)
(iv)
(v)
(vi)
(vii)
(viii)
(ix)
(x)
(xi)
(xii)
(xiii)
(xiv)
(xv)
(xvi)
1969 1970 1971 1972 1973 1974 1975 1976 1977 1978 1979 1980 1981 1982
1 2 3 4 5 6 7 8 9 10 11 12 13 14
120 120 120 120 120 120 120 120 120 120 120 120 120 120
68.5 56.0 66.0 55.0 64.0 52.5 56.0 65.0 63.0 66.0 66.0 61.0 75.0 75.0
89.0 71.0 81.0 72.0 85.0 71.5 73.0 78.3 87.0 73.0 79.0 78.0 91.0 106.0
48.0 39.3 46.3 38.6 44.9 36.8 39.3 45.6 44.2 46.3 46.3 42.8 52.6 52.6
62.4 49.8 56.8 50.5 59.6 50.1 51.2 54.9 61.0 51.2 55.4 54.7 63.8 74.3
73.0 59.7 70.4 58.7 68.2 55.9 59.7 69.3 67.2 70.4 70.4 65.1 80.0 80.0
Main Group 1 2 3
1 2 3 4 5 6 1 2 3 4 5 6 1 2
73.0 59.7 70.4 58.7 68.2 55.9 59.7 69.3 67.2 70.4 70.4 65.1 80.0 80.0
55.9 58.7 59.7 68.2 70.4 73.0 59.7 65.1 67.2 69.3 70.4 70.4 64.5 68.4
1 2 3 4 5 6 7 8 9 10 11 12 13 14
42.9 46.1 47.7 50.2 53.4 54.6 55.9 57.5 57.9 58.7 59.6 59.7 59.7 64.5
0.033 0.067 0.100 0.133 0.167 0.200 0.233 0.267 0.300 0.333 0.367 0.400 0.433 0.467
-1.2241 -0.9962 -0.8340 -0.7006 -0.5832 -0.4759 -0.3752 -0.2790 -0.1856 -0.0941 -0.0033 0.0874 0.1788 0.2716
TABLE A-1: TABULATION OF EXTREME WIND DATA SET (CONTD.)
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1A
TABLE 1B
TABLE 1B
TABLE 1B
TABLE 1B
TABLE 1C
TABLE 1C
TABLE 1C
TABLE 1C
(i)
(ii)
(iii)
(iv)
(v)
(vi)
(vii)
(viii)
(ix)
(x)
(xi)
(xii)
(xiii)
(xiv)
(xv)
(xvi)
1983 1984 1985 1986 1987 1988 1989 1990 1991 1992 1993 1994 1995 1996 1997
15 16 17 18 19 20 21 22 23 24 25 26 27 28 29
120 120 120 120 15.5 30.0 6.5 6.5 6.5 6.5 6.5 6.5 6.5 6.5 6.5
72.0 64.1 90.0 60.5 58.0 45.9 40.0 42.0 26.5 33.0 29.5 35.5 31.0 45.0 28.5
94.0 84.0 121.0 80.0 74.0 74.0 53.0 60.0 51.0 59.0 51.0 55.0 61.0 68.0 47.0
50.5 45.0 63.1 42.4 54.4 39.2 37.6 35.9 28.2 35.1 31.4 37.8 33.0 47.9 30.0
65.9 58.9 84.8 56.1 69.5 63.3 49.8 51.3 54.2 62.7 54.2 58.5 64.9 72.3 50.0
76.8 68.4 95.9 64.5 82.8 59.6 57.2 57.9 42.9 53.4 47.7 57.5 50.2 72.8 46.1
4 Remainder Group 1
3 4 5 6 1 2 3 4 5 6 1 2 3 4 5
76.8 68.4 95.9 64.5 82.8 59.6 57.2 57.9 42.9 53.4 47.7 57.5 50.2 72.8 46.1
76.8 80.0 80.0 95.9 42.9 53.4 54.6 57.9 59.6 82.8 46.1 47.7 50.2 57.5 72.8
15 16 17 18 19 20 21 22 23 24 25 26 27 28 29
65.1 67.2 68.2 68.4 69.3 70.4 70.4 70.4 72.8 73.0 76.0 80.0 80.0 82.8 95.9
0.500 0.533 0.567 0.600 0.633 0.667 0.700 0.733 0.767 0.800 0.833 0.867 0.900 0.933 0.967
0.3665 0.4642 0.5657 0.6717 0.7836 0.9027 1.0309 1.1707 1.3254 1.4999 1.7020 1.9442 2.2504 2.6738 3.3843
TABLE A-2: VARIANCE, STANDARD DEVIATION AND EFFICIENCY FOR LIEBLEIN TECHNIQUE
I
PG(XG)
YG
X
XG
VAR(XG)
SIG(XG)
Efficiency, E
1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29
0.033 0.067 0.100 0.133 0.167 0.200 0.233 0.267 0.300 0.333 0.367 0.400 0.433 0.467 0.500 0.533 0.567 0.600 0.633 0.667 0.700 0.733 0.767 0.800 0.833 0.867 0.900 0.933 0.967
-1.224 -0.996 -0.834 -0.701 -0.583 -0.476 -0.375 -0.279 -0.186 -0.094 -0.003 0.087 0.179 0.272 0.367 0.464 0.566 0.672 0.783 0.903 1.031 1.171 1.326 1.500 1.702 1.944 2.250 2.673 3.385
42.9 46.1 47.7 50.2 53.4 54.6 55.9 57.2 57.5 58.7 59.6 59.7 59.7 64.5 65.1 67.2 68.2 68.4 69.3 70.4 70.4 70.4 72.8 73 76.8 80 80 82.8 95.9
50.811 52.599 53.871 54.917 55.840 56.681 57.470 58.227 58.958 59.676 60.389 61.100 61.817 62.546 63.290 64.056 64.853 65.684 66.561 67.497 68.502 69.598 70.814 72.182 73.765 75.669 78.069 81.387 86.973
4.015 3.337 2.961 2.719 2.556 2.448 2.382 2.351 2.351 2.379 2.436 2.520 2.633 2.777 2.955 3.169 3.426 3.732 4.095 4.531 5.051 5.682 6.460 7.432 8.686 10.377 12.793 16.654 24.527
2.004 1.827 1.721 1.649 1.599 1.565 1.543 1.533 1.533 1.543 1.561 1.588 1.623 1.667 1.719 1.780 1.851 1.932 2.024 2.129 2.247 2.384 2.542 2.726 2.947 3.221 3.577 4.081 4.952
0.733 0.761 0.788 0.815 0.841 0.866 0.890 0.911 0.931 0.948 0.962 0.973 0.981 0.986 0.988 0.988 0.986 0.981 0.975 0.967 0.959 0.949 0.938 0.926 0.914 0.901 0.886 0.870 0.849
X = Ranked Observed Data XG = a G + b G YG = 60.414 + 7.845 YG
27
Return Period (Year)
==> picture [373 x 254] intentionally omitted <==
----- Start of picture text -----
1.001 1.01 1.1 1.2 1.3 1.4 2 3 4 5 10 25 50 100 200 300 500 1000 5.5 5 4.5 4 3.5 3 5 10 20 30 40 50 60 70 80 90 95 96 97 98 99 99.5 99.7 99.8 99.9 Probability [100 M(N+1)] -2 -1 0 1 2 3 4 5 6 7 Reduced Variate Natural log of Wind Speed (km/h) ----- End of picture text -----
FIGURE A1: PLOT OF FRECHET TYPE DISTRIBUTION ON EXTREME PROBABILITY PAPER USING LIEBLEIN TECHNIQUE
==> picture [373 x 277] intentionally omitted <==
----- Start of picture text -----
Return Period (Year) 1.001 1.01 1.1 1.2 1.3 1.4 2 3 4 5 10 25 50 100 200 300 500 1000 130 120 110 100 90 80 70 60 50 40 30 5 10 20 30 40 50 60 70 80 90 95 96 97 98 99 99.5 99.7 99.8 99.9 Probability [100 M(N+1)] -2 -1 0 1 2 3 4 5 6 7 Reduced Variate Wind Speed (km/h) ----- End of picture text -----
FIGURE A2: PLOT OF GUMBEL TYPE DISTRIBUTION ON EXTREME PROBABILITY PAPER USING LIEBLEIN TECHNIQUE
Return Period (Year)
==> picture [376 x 258] intentionally omitted <==
----- Start of picture text -----
1.001 1.01 1.1 1.2 1.3 1.5 2 3 4 5 10 25 50 100 200 300 500 1000 130 120 110 100 90 80 70 60 50 40 30 5 10 20 30 40 50 60 70 80 90 95 96 97 98 99 99.5 99.7 99.8 99.9 Reduced Variate Wind Speed (km/h) ----- End of picture text -----
FIGURE A3: PLOT OF GUMBEL TYPE DISTRIBUTION ON EXTREME PROBABILITY PAPER USING LEAST SQUARE METHOD
TABLE A-3: EXPECTED 3S-EXTREME WIND SPEEDS (KM/H) AT A TYPICAL SITE FOR DIFFERENT EXTREME VALUE ANALYSIS TECHNIQUES
Mean Recurrence Interval (years)
Expected Mean Extremes for Distribution Type/Technique
Expected Mean Extremes for Distribution Type/Technique
Expected Mean Extremes for Distribution Type/Technique
Expected Mean Extremes for Distribution Type/Technique
Expected Mean Extremes for Distribution Type/Technique
Expected Mean Extremes for Distribution Type/Technique
50 100 1000
Gumbel Type/ Lieblein
Frechet Type/Lieblein
Gumbel Type/ Least Square
Mean Value
Mean+1s Value
Mean Value
Mean+1s Value
Mean Value
Mean+1s Value
91.02 96.50 114.6
96.62 102.98 124.02
97.51 106.52 142.67
106.13 117.54 164.67
100.17 107.51 131.77
112.78 120.21 143.77
31
REFERENCES
1.
AERB Code of Practice on Safety in Nuclear Power Plant Siting AERB code No. AERB/SC/S, Atomic Energy Regulatory Board, Government of India, Mumbai, (1990).
2.
INTERNATIONAL ATOMIC ENERGY AGENCY, Extreme Meteorological Events in Nuclear Power Plant Siting Excluding Tropical Cyclones- Safety Series No. 50-SG-S11A (1981).
3.
INTERNATIONAL ATOMIC ENERGY AGENCY, Design Basis Tropical Cyclone for Nuclear Power Plants - Safety Series No.50- SG- S11B (1984).
4.
BUREAU OF INDIAN STANDARDS, Code of practice for Design Loads (other than earthquake) for Buildings and Structure, Part-3 Wind loads, IS: 875 (Part 3), (1987).
5.
VESTAL, C.K., Fitting of Climatological Extreme Value Data, Climatological Services Memo. No.89, Weather Bureau, U.S. Department of Commerce, Washington D.C. (1961).
6.
SHELLARD, H.C., Extreme Wind Speeds for the United Kingdom for Periods Ending 1963, Climatological Memo No.50, Meteorological Office, Bracknell, Berkshire, U.K. (1965).
7.
KINTANAR, R.L., ‘Climatology and Wind Related Problems in the Philippines’, Building Science Series 56, Development of Improved Design Criteria to Better Resist the Effects of Extreme Winds for Low-Rise Buildings in Developing Countries, National Bureau of Standards, U.S. Department of Commerce, Washington, D.C.(1975) 28.
8.
JENKINSON, A.F., The frequency distribution vs the annual maximum (or minimum) values of meteorological elements, Quart. J.R. Meteorl. Soc. 81 (1955)158.
9.
GUMBEL, E.J., On the Frequency Distribution of Extreme Values in Meteorological Data, Bull. Am. Meteorol. Soc., 233 (1942) 95.
10.
GUMBEL, E.J., Statistical Theory of Extreme Values and Some Practical Applications, National Bureau of Standards, Applied Mathematics Series, No. 33, Washington D.C. (1954).
11.
GUMBEL, E.J., Statistics of Extremes, Columbia University Press, New York (1958).
12.
FISHER, R.A., TIPPETT, L.H.C., ‘Limiting Forms of the Frequency Distribution of the Largest or Smallest Number of a Sample’, Proc. Camb. Philos. Soc. Vol. 24, Part 2 (1928).
32
13.
R.R. KINNISON, Applied Extreme Value Statistics, Macmillan Publishing Company, (1984).
14.
LIEBLEIN, J., ‘A New Method of Analyzing Extreme Value Data’ National Advisory Committee for Aeronautics, Technical Note 3053, Washington D.C., (1954).
15.
CRUTCHER, H.L., NICODEMUS, M.L., A preliminary Note on Mean Recurrence Intervals and Their Misuse, Environmental Data Service, U.S. Department of Commerce, Ashville, North Carolina (1976).
16.
NEWBERRY, C.W., EATON, K.J., Wind Loading Handbook, Building Research Establishment Report, Department of the Environment, London (1975).
17.
DAVENPORT ALAN G, Basic Wind Speed And Dynamic Pressure.
18.
AERB safety guide ‘Design Basis Flood for Nuclear Power Plants on Inland Sites’ (AERB/SG/S-6A), Atomic Energy Regulatory Board, Government of India, Mumbai, (1998).
19.
AERB safety guide ‘Design Basis Flood for Nuclear Power Plants at Coastal Sites’ (AERB/SG/S-6B), Atomic Energy Regulatory Board, Government of India, Mumbai, (2002).
20.
LOWERY, M.D., NASH, J.E., ‘A Comparison of Methods of Fitting the Double Exponential Distribution’, Jour. of Hydrology, 10, (1970).
21.
JOWITT, P.W., ‘The extreme value type-I distribution and the principle of Maximum Entropy’, Jour. of Hydrology, 42, (1979).
22.
PHIEN, H.N., ‘The Extreme Value Type-I Distribution and the Principle of Maximum Entropy-Comments’, Journal of Hydrology, 47, (1980).
23.
GREENWOOD, J.A. et al, ‘Probability Weighed Moments: Definition and Relation to Parameters of Several Distributions Expressible in Inverse Form’, Water Resources Research, 15(5), (1979).
24.
V.N.BAPAT, V.ABROL AND V.V.SHIRVAIKAR, HEALTH PHYSICS DIVISION, Graphic Program for Extreme Value Analysis, Bhabha Atomic Research Centre, Government of India, Mumbai, (1987).
25.
SHARMA, L.N. AND SHIRVAIKAR, V.V., ‘Extreme Value Statistical Analysis of Meteorological Parameters at Nuclear Power Station Sites in India’, B.A.R.C./ I-700, Bhabha Atomic Research Centre, Government of India, Mumbai, (1982).
26.
WEISS, L.L., ‘Ratio of true to fixed interval maximum rainfall’, Journal of Hydraulic Division, American Society of Civil Engineering, 90 (1964), 77.
33
LIST OF PARTICIPANTS
COMMITTEE TO PREPARE GUIDES & MANUALS FOR SAFETY IN NUCLEAR POWER PLANT SITING (CPSGS)
Dates of meeting
: September 15, 1992 December 19, 1997 October 10, 1992 August 20, 1998 October 21, 1992 January 8, 1999 November 18, 1992 June 25, 1999 December 8 & 9, 1997 October 9, 2001
Members and Invitees of CPSGS:
Shri S. Krishnan: NPCIL (Former) Dr. V.N. Bapat *: BARC (Former) Dr. A.K. Ghosh: BARC Shri R.P. Sudarshan: NPCIL (Former) Shri G.K. De: AERB (Former) Shri S.T. Swamy: AERB Shri T.M. Krishnamoorthy*: BARC (Former) Shri K. Srivasista (Member-Secretary): AERB Shri L.N. Sharma*: NPCIL/NAPS
-
Authors of the draft of this Guide
34
ADVISORY COMMITTEE FOR REGULATORY DOCUMENTS ON SAFETY IN NUCLEAR POWER PLANT SITING (ACRDS)
Dates of meeting: March 30, 2005 May 18, 2005 August 14, 2006 Members and Invitees of ACRDS: Shri G.K. De (Chairman): AERB (Former) Dr. A.K. Ghosh: BARC Dr. Prabir C. Basu: AERB Dr. V.N. Bapat: BARC (Former) Shri A.R. Sundararajan: AERB (Former) Shri R.P. Garg: NPCIL Shri K. Srivasista: AERB Shri Roshan A.D. (Member-Secretary): AERB
35
ADVISORY COMMITTEE ON NUCLEAR SAFETY (ACNS)
Date of meeting: June 22, 2006 Members of ACNS: Shri G.R. Srinivasan (Chairman): AERB (Former) Shri H.C. Hiremath: HWB (Former) Shri R.K. Sinha: BARC Shri H.S. Kushwaha: BARC Dr. S.K. Gupta: AERB Shri S.S. Bajaj: NPCIL (Former) Prof. J.B. Doshi: IIT, Bombay Shri D.S.C. Purushottam: BARC (Former) Shri A.K. Anand: BARC (Former) Shri S. Krishnanunny: BARC (Former) Shri K. Srivasista (Member-Secretary): AERB
Date of meeting
36
PROVISIONAL LIST OF SAFETY GUIDES UNDER SITING CODE
Safety Series No.
Title
AERB/SC/S AERB/NF/SG/S-1 AERB/SG/S-2 AERB/NF/SG/S-3 AERB/SG/S-4 AERB/NF/SG/S-5 AERB/SG/S-6A AERB/SG/S-6B AERB/SG/S-7 AERB/NPP/SG/S-8 AERB/SG/S-9 AERB/NPP/SG/S-10 AERB/SG/S-11
Code of Practice on Safety in Nuclear Power Plant Siting Atmospheric Dispersion and Modelling Hydrological Dispersion of Radioactive Materials in Relation to Nuclear Power Plant Siting Extreme Values of Meteorological Parameters Hydrogeological Aspects of Siting of Nuclear Power Plants Methodologies for Environmental Radiation Dose Assessment Design Basis Flood for Nuclear Power Plants on Inland Sites Design Basis Flood for Nuclear Power Plants at Coastal Sites Human-Induced Events and Establishment of Design Basis Events Site Considerations of Nuclear Power Plants for Off-site Emergency Preparedness Population Distribution and Analysis in Relation to Siting of Nuclear Power Plants Quality Assurance in Siting of Nuclear Power Plants Seismic Studies and Design Basis Ground Motion for Nuclear Power Plant Sites
37
AERB SAFETY GUIDE NO. AERB/NF/SG/S-3
Published by: Atomic Energy Regulatory Board Niyamak Bhavan, Anushaktinagar Mumbai - 400 094 INDIA.
==> picture [14 x 6] intentionally omitted <==
----- Start of picture text -----
BCS ----- End of picture text -----
