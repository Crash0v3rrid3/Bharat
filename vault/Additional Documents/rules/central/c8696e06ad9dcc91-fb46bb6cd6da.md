---
doc_id: "06ef0909a20f017c6cfad5e124401981ce01919f72c83db33de95898b4f2a60c"
document_title: "Technical Field Specification for e-Invoices (Schema)"
document_type: "Rules"
document_jurisdiction: "Central"
issuing_authority: "ICEGATE / Government of India (Ministry of Commerce and Industry)"
issue_date: "2019-07-29"
source: "https://huggingface.co/datasets/KanoonGPT/indian-legal-documents/tree/2076bfec32606be71d5d86d5964678b9ee5fac9a"
source_license: "Apache-2.0 (compilation)"
text_sha256: "fb46bb6cd6dae8f4b45f45df91bd9627f6a448cc10137ec16d2d1562697945ce"
verification: "unverified_source_transcription"
---

# Technical Field Specification for e-Invoices (Schema)

|Sr;<No.” |!|Sr;<No.” |!|“Technical?| mameof theHeld| |“Technical?| mameof theHeld| | [5 |, | | | | Technical: ‘FieldSpecification| | | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|. Basic. -}Detalta Sm 1.0| Version||| = | Ld|| Version Wucber| Ty| | String(Max. Lengti:6}| | | This is version ofthe e- invoiceschema. Itwillhe usedtokeeptrackofversion|
|||||||||||||efInvoicespecification.|
| 1.1| || IRN| | 1. | | invoice Reference Nuzober| Mandate| sa|| String(Lengih:64}| aScl2dend| This will be a unique 27433217| reference number for the eerDRGO13| ieice. FSGRO4EL||||
|||||||||||229||However,thesupplierwill|
|||||||||||||not be populating this|
|||||||||||||field,|
|||||||||||||‘Theregistrationrequestmay|
|||||||||||||not have this field|
|||||||||||||populated,|
|||||||||||||The Invoice Regisiretion|
|||||||||||||Portal(IRP}willgenerate|
|||||||||||||thisIRNandrespondtothe|
|||||||||||||registrationrequest. |
|||||||||||||invoiceisvalidonlywhen |
|||||||||||||ithastheBRN.Hence,thisis |
|||||||||||||markedasmandatoryfield. |
| 1.2| SupplyTy| 1-1 peCode |||||| Codesfor SupplyType | Mandate| EnumeratedList |ry ||| B?B/B2C/| Thiswillbethecodeto SEZWPIS| identifytypeafsupply. EZWOPE |||
|||||||||||XP ||BB:BusinesstaBusiness |
|||||||||||WPEXP || |
|||||||||||WOPRDE| B20:BusinesstaConsumer |||
|||||||||||XP || |
|||||||||||||SEZWP:FoSEZwith |
|||||||||||||Payment |
|||||||||||||SEZWOP:ToSEZwithaut |
|||||||||||||Payment |
|||||||||||||EXPW?P;Exportwith |
|||||||||||||Payment |
|||||||||||||EXPWOP:Exportwithout |
|||||||||||||Paprient |
|||||||||||||BEXP:DeemedExport |
| | 13 | |Bocument_| Type_Code || | 1.1| Code ferDoognent Type | | | Mandato ry | |EaumeratedList | INV CRN/ BBN | / | TypeofDocument: ENVferInvoice, |
| | | || || | | | | | | CRNforCreditNote, |
DBNforDebitnote.
14
`
Bocument_
<br>ust`
t..1
Document Number
`Mandate
<br>Ty`
15
`
Document_
<br>Date`
3.2
Document Date
`Mandate
<br>ry`
1.6
`
Additional_
<br>Currency<br>Cade`
0..1
Additional `Optional
<br>CurrencyCade`
INR.
One such additional
currencymaybemsedinthe
invoice,asperlistpublished
under1804219standard.
Listpublishedandupdated
fom time to time a
https://www.icepate.pov.i
n/WebappliCUR_ENOQ
LF
`
Reverse_C
<br>haree`
Oh2
Reverse Charge
`Optional
`
18
`
HOSTAppl]<br>icabilityce<br>spite_Suppi<br>fer_and_Re<br>ciplent_loe<br>atedisa`
6.1
GST Applicability despite Supplierand Recipient locatedin
`Optional
`
String(Length:J}
2..
me State/UT `
Document<br>Period==`
sare SeateAUT
_ \Optiona ee
L.
21
`
Bocument_<br>PeriodSter<br>t_Date`
PeriodStart Date
ry
String @OMMAYYY)
21/G7/201 9
(Thisfieldismandatory
onlyifthissectionts
selected)
2.2
`
Dooument_}<br>PerilBad<br>_Date`
1.3
Document PeriodEnd Date
`Mandato
String<br>ry<br>{ODAIMAYYY`
Thisfieldiymandatory
ontpifthissectioni
selected}
| 3.| °\/|| || Preceding: Docuinent +Contract| | | | | | | | | | | | || ‘Header forPreceding ’ Document/Contract: Reference”|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|||| Reference. | | | | | | | | | | | | | |
| 3.1 >.)|| | || Preceding Document: Reference:| | | Spe| ist| ea| on HMa | f| | sigs| | "(| tf wer| Sub-headerforPreceding ioeaniet)pelea aa hh SU||
| 3,11| ||| Freceding_| 1.1 Document_ amber||| Preceding Document Number||| Manda:| String(Max ory length:16)||||| Sa/12019| | This is the reference of origina! «=documentfinvoice tabeprovidedoptionallyin thecaseofdebitorcredit|
|||||||||||||||||notes.|
|||||||||||||||||Credit/Debit notes, against|
|||||||||||||||||invoicescanalsobereferred||
|||||||||||||||||here.|
| 3.4.2|| |Preseding_ Decument_|| | | 1.1| = Dateof Preceding| | | Mandator| ¥| | String (BE/MMAVYYY)||| ZUCT20 19| (This figidismandatoryanly ifthissectionisselected) |Date of preceding! decumentnveice,||
||||Date|||Document||||||||||(Thisfleldismandatoryond,|
|||||||||||||||||ifthiesectionteselected)|
| 3.4.3|| |Other_ Reference||| 0.1| Other Reference||| Optional| || Soting(Max length:20)||| KOLO:|| ‘Thisfieldistoprovideany additionalreference¢.2. specificbranch,theirwaer|
|||||||||||||||||ID,theiremmloyeeID,sales|
|||||||||||||||||centrereferenceotc. |
| 3.2|| |Receipt Contract References: || = |: | |: | | | | | | | | | | Sub-headerforReceipt/ xr Sontagaeerenesas*. ‘ % |
| 42.1|| |ReceiptAd|0.1 vice_Refere nce Le |||| |ReceiptAdvice| Reference. ||| Optional | | | String(Max lengih203|| °| CREDITIO || This“reference is kept fon asertoprovidenumber olf theirreceiptadvicetotheir customer,13liewofadvance, |
| 3.2.2|| |ReceiptAd viceDate || | | 6.1 | |DateofRecep] Advice ||| Optional | | | Senin; (BDMMAYYY?||| 2U07/2019| || Dateofissueofreceipt advieeforadvance. |
| | 423| |Tender_or_| Lot!Referen| se ||| 0..1 | Tenderor Reference | Lot | | |Optional | | | Suing(Max length:20)||| TENDERI ANZO20— | | |Thisreference iskept for |mentioning numberordetails ofLoiorTender,ifsupphes arethadewadersuchLotor |
|||||||||||||||||tender. |
| | 3.24| |ContractRe| ference ||| 0.1 | Contract Reference | || Optional | | | String fongth| (Max 20)| | OONT2307|Fhisreference iskeptfo7 2819 mentioningcontractnurnber, ifsuppliesaremadeunder |||
|||||||||||||||||anyspecricContract |
| | 3.2.5 || |Bxtemai_R eferenee | | | 4.2 | |Extemal Reference | || Optional | | | StringCex length:20}|| | EXT#3222 || An additional field for provision of any additionalexternal |
|||||||||||||||||referencenumberforthe |
|||||||||||||||||Supply. |
| | 5.2.6 || |ProjectRef] etence || 6.1 | Project Reference | | | Optional | | | String(Max length:26} || | PIFCODE ol || |Thisreference iskeptfor mentioningprojectmunber, ifsuppliesaremadeunder anyspecificproject |
| 3.2.7| | PO _RefNum| | PO _RefNum| | 0.1| POReference| Optional| Striag(Max Number length:id}| POReference| Optional| Striag(Max Number length:id}| POReference| Optional| Striag(Max Number length:id}| POReference| Optional| Striag(Max Number length:id}| Vendor PO/L| Thisisthereference temberofPurchaseOrder||
|---|---|---|---|---|---|---|---|---|---|---|---|
| 32.8| |PORefD ete|| || 0.1| POReference| Gptionsl| String Bate (DDMMAYYY}|||| Zi/07/201| ThisisthedateofPurchase Order,|||
| 4.°°Supplier©, ©) 8]Informatio| n i|||| fet. oe2 ee rae|| ‘| seen gt| Mandath [ory | |i,Fe8 is ie ens| =| |Header, for= (Supplier “|Information0s}: he weet|-|
| 4.)| |Supplier 2 epalName|| | | 1.3| SupplierLegal Name|| |Mandato ry| String(Max. llength::00)|| LegalName,9sappearing inPANoftheSupplier||
| 42| |Supplier_Tr| adeName||| €..1| TradeNameof| Suppliar|| Optional| String(Max lent:100)|| ABC ‘Traders| Asamebywhichthe Supphetisknown,Le. BusinessNanie,otherthan||
|||||||||||legalaame||
| 4.3| | Supplier, GSTIN| || Ll| GSTINof Supplier| | Mandato| String(Lengit:15} FY|| |29AADFV TSRIOLAR| |GSTINoftheSupplier | |
| 44| |Supplier Address]|| || 1.1| Supplier Address1 | | Mandate ry| |String(Max length:10)| #+23» 320,Flat No.3,| +Address1 oftheSupplier |(Buikhng/Flatne., Read‘Street,Localityetc.)||
||||||||||Nalanda|||
||||||||||Aparirent|||
||||||||||s,MG|||
||||||||||Road,|||
||||||||||Vasanth|||
|||||||||| Nagar|||
| 4.5 | |Supplier Address? || |6.1 || Supplier AddressZ | | Optional | |String(Max Jengih:1603 | #123 120,Flat ‘Na,3, | Address2 oftheSupplier |(Buillding/Flatno., Road/Street,Localityete.}, | |
| || | | | || | |Nalanda Apartment ||ifany ||
| || | | | || | |3,MG | ||
| || | | | || | |Road, | ||
| || | | | || | |Vasanth | ||
| || | | | || | |__| Neger | ||
| 4.6 | |Supplier PE)1.3 |||| SupplierPlace || |Mandato | |String(Max |Bangalore ||LocationoftheSeppller ||
| ||sce | | | || ly | jength:50)} | | (Ciy/Town/Village) | |
| 4.7 | |Supplier St]1.1 ateCade |||| SupplierState Code || |Mandato ry | |EnomeratedList | 28 | StateCodeoftheSupplicr asperGSTSystern | |
| || | | | || | | |Listpnblishedandupdated ||
| || | | | || | | |fomtinetotimeat ||
| || | | | || | | |htips://Awww.icegate.gov.i ||
| || | | | || | | |n/Webappl/STATEEN ||
| || | | | || | | |8 ||
| 4.8 | |Supsiier neode || Pi] | 1.1 | Supplier Code | PIN) | |Mandato ry | |Nuatber(Length: | 6}| 560087 | PINCodesoftheSupplier ‘Locality | |
| 49 | | |Supplier, Phone | |0.1 || Supplier Phone | | Optional | |String{Max length:12) | 999909999| Contactnumberofthe 9 Supplier || |
| 4.10 || |Supplier B| 0.1 mail ||| Supplier mad | e- | Optional | |Sering(Max length:100) | supplier@| e-mailIDoftheSupplier, abc.com asperREGEX(Regular || |
| || | | | || | | |Expressions}pattern ||
5,
>
=i
-)Recipient Informatio ae t
+HeaderforRéecipieat ts Information=> Beal r:
§.1
`
Recipient
<br>Legal_Nam`
i..1
Recipient LegalName
String(Max. `
ty<br>length:190)`
é
S2
`
Reeigient,
<br>‘Trade_Nam`
0.3
Recipient TradeName
`Optional
`
8
3.3
`
Recipient,
<br>GSTIN`
1.1
GSTINof Recipient
`
Mandete
URP
URP:Incaseofexporisor
fsuppliesaremadeto
imregisteredpersons
54
`
PlaceOf8]<br>upply_State<br>_Code`
LI
Placeof `Mandete
<br>Supply(State
ry<br>Cade}`
fromtimetotimeat
n/Webappl/STATEEN
e
4.3 56 57 5.8
`
Recipient
£3<br>Address]<br>
Recipient
QE<br>Address?<br>
Recipient,
1.3<br>Place<br>
| 59| |Recipient| 0.1 _Pincode| |Recipient| 0.1 _Pincode| RecipiontPEN| Optional| Number(Length:6) Code| RecipiontPEN| Optional| Number(Length:6) Code| |560002| | PINcodeoftheRecipient locality.| |
|---|---|---|---|---|---|---|---|---|
||||||||incaseofexport,Pincade||
||||||||neednotbementioned,||
| $.10| |CountryC | ode_ofEx port| G1| CountryCode| Optional| EnumeratedList ofExport|| AN|| Codeofcountryofexport asperISO3166-1alpha-2 / IndianCustorasEDI systern.||
||||||||Listpublishedandupdated||
||||||||fromtimetotimeat||
||||||||https://wwww.icegategov.||
|||||||"||n/Webappl/COUNTRY.||
||||||||ENO||
| $11| |Recipient| Phone| G1| Recipient Phone| Optional| String(ax lenpth:i2)| 080222332 a| | Contactnumberofthe Recipient||
| $12| |Recipient#) maiIb| 1| Recipiente- mailID| Optional| String(Max fength:398)| billing@x YEcOTE| |e-mail{>oftheRecipient, asperREGEX(Regular Expressions}patiern|||
| 6.| Payee) | “| Informatio,|’ | | | | | | "Header 2for Payee. }|. Information~ > |: |
| 6 | | | PayeeName | Optional‘String(Max length:100}| RameshK | | Nameoftheparsonioshor paymentistobemade| |
| 62| | | PayeeBank Ageourt| Optional| StringOvfex Jength!18}| 386880174 él| | |BankAccountNumberof Payee| |
|| || ‘Number||||||
| 6.3| |ModeofP| ayment| 0.1| Madeof Payment| Ontional| Siring(Max Tength:£8)| Direct Transfer|| ModeofPayment: |Cash/Credit/DirectTransfer et.| |
| 64| Dank _BranchC ode| 6.1| Bank BreachCode| Gotlonal| String(Max length:FT)| SBING876 343| | |indianFinancialSystem Code(IFSC)ofPayee's BankBranch| |
| 6.5| |Payment_T| eres| 1| Payment Terms| Gptional| String(Max length:100)| Text|| TermsafPayment,ifany, wihtheRecipientcanbe provided,| |
| 6.6| Payment In| strection| 0.3| Payment Tnsiruction| Optional| String(Max Jength:100}| Text|| Instruction,ifany, regardingpaymentcartbe provided| |
| 6.7| |Credit_Tra| 0.1 osfer_Term|| |Credit Transfer| Optional| String(Max length:2003| Text|| Termstospecifycredit transferpayments.| |
|| 8|| Temas||||||
| 68 | |DirectDeb| it_Terms | 6.1 | DirectDebit ‘Terms | =|Options! String(Ma xlength:100} | Text | | Terms,fany,tospecifya directdebit | |
| 69| | Credit_Day 8| Credit_Day 8| |0.1| |0.1| |CreditDays| |Optional| |Numeric leagth:4} | |Numeric leagth:4} | (Max | | | | 30 | | Numberofdayswithin whichpaymentisdue. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| %| DeliveryI formation|| |||| i e|| | | | | ne| Header) for’. Delivery Information: }|
| 71=||| ShipTo_D| etodls| | @.1| |ShipTa Details| Gpitional| || Refer A|| 1.0||| Detailsoflocatonta whichthesupplyhastebe delivered.|
| 72| Dispaich F)6.1 zomDetail 5 Erm e zZ |item nee||||| |Dispatch FromDetails _| Optional| | | ReferA _|| i].|| | HeaderforInvoiceItem= Detailsee Detailsoflocationfrom whereSuppiyhastobe dispatched. |
||:DeiailsBe||||||||||||| FAY|
| 83| || Hem_List|||||||||||| Providesinformationabout the goods anid services|
|||||||||||||||beinginvoiced, |
| pane| | Document’ Total| | 1.| | | | | | | | | | | TolalDetails’ |
| 97%| | | Decument_| Foetal_Deta|| 1.7| ® Docament TotalDetalis| Mandat | ory| | | | | | | | oe Detalisofdecamenttotat inchedingtaxes.|
| 10.:| | || ils Extra 2? Informatio: || | | | | | | | | | | HeaderforExtra Information“~~ |
| 10,1| || Tax_Schem e || | TaxScheme | |Mandat ory | |String (Max jength: || 10)| | | GST| | Tospecifythetavlevy applicable~ GSTsThiv field ismandatoryonlyff thisseetionisselected} |
| 19.2| || Remarks| | O..1| |Remarks | Optional| || String jax jength:| i004|| | Newbatch items submitted| | |A textualolethatgives unstrectured information that iy relevant to the Invoice as a whole cg, |
|||||||||||| |||reasonsforanycorrection |
|||||||||||| |||aqassigninertneteincase |
|||||||||||| |||theinvoicehasbeen |
|||||||||||| |||factoredetc. |
| 103| |PartCode| ||| 6.1| |PortCede | Optional| || Enumerated|| List| | | Alpha numeric|| in.caseafexport/supply to SEZ, port cede can be |
|||||||||||| |||mentioned as per indian |
|||||||||||| |||Customs EDL System |
|||||||||||| |||(CES), ifapplicableand |
|||||||||||||||available at the time of |
|||||||||||||||reportinge-Invoice. |
|||||||||||||||Listspublishedandupdated |
|||||||||||||||fromtimetetimeatbelow |
|||||||||||||||URLs: |
| || | || | | |||| |||EDIPortCodes: |
==> picture [452 x 599] intentionally omitted <==
| 12.1| Transporter Ti}| a1| Transporter iD| Option al| |String(Length: 13)| 2AADEWIS a9C1ZG| Registration/ Barolment Numberofthefransparter|
|---|---|---|---|---|---|---|---|
||||||||{Thisfieldisrequiredif|
||||||||PortedofE-waybillhasto|
||||||||beponerated}|
| 122| Trans_Mod| Qed| Modeof ‘Transportation| Optional| EnumeratedList| 1é2fase| ‘Option tebeprovidedbased oamodeoftransport availableon¢-WayBill|
||||||||Portal|
||||||||1forRoad:|
||||||||2forRail;|
||||||||3forAin|
||||||||4forShip|
||||||||(Thisfieldisrequiredif|
||||||||Part-Bofe«waybilltsalsa|
||||||||tebegenerated)|
| 12.3| Trans,Diste nce| ial| Distanceof ‘Transportation| Maendato ry| Number(Max length:4)| 200| DistanceofTransportation {Thisfieldismandatary|
||||||||onlyifthissectionis|
||||||||selected}|
| 12.4| ‘Transporter _Name| 6.2| Fransporter Name| Optional| Siring(Max length:100} | Spburthi ‘Transporters | NameoftheTransporter |
| HB 12.7 128 | ‘Trans_DBoc _Ne. ‘TransDoc _Date VehicleNe VehicleTy pe | 0.4 0.1 o1 0.1 | ‘Transport Document Number ‘Transport Vehicle ‘Number VehicleType | Optional Optional Gptional Optional | StringMax length:13} String (OD/MMAYYY) String(Max. lonpth:20) EnumerationList | ASAd746 21/0729 KAIQRAI23 4or KAI2K1234 or KAt23456 orKARIO3¢6 oiR | TransportDocument Number (Thisfieidismandatoryif modaofTransportisRail or4irorShipi DateofTransport document. fThizfieldismandatoryif modeofTransportisRaif orAirorShip} VehicleRegistration umber (Thisfieldismandatoryif wmodeafFrensporttsRoad) Tomentionnatureof vehicle: Oo:Over-Dimensional Cargo R:Regular (Thisfieldismandataryif Part-Bafawaybillisaise icbegenerated) |
| ALO| | | | | | | | | | | ‘|| Header'forAnnexureAo! "1.0:Ship'TDetnils2-4|
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| “Sr Ne.)||| Parameter c.Naines|| | | | ry| | | | | xplanatoryNotes__| s ie eda|
|ie||||| | oor”|||||||
|ie|| Seed| ola|| eel| oe|| fe| | ncaa| | esl WS|
| A160 at| | || ShipTo_Le| 1.1 galName|| |SbipToLepal| Mandato| String Nerne ry (Maxlength:100)|||| ABC-]Lid.||| |LegalNameoftheentityto whom the supplies are shippedto.||
|||||||||||||(Thisfieldismandatory|
|||||||||||||only if ihis section bs|
|||||||||||||selected)|
| AVG 2| | || ShipTo_Tra| 0.1 de_Name|| ShipToTrade| Optional| Sting Name (Maxlength:160)|||| XYZ-!|||| ‘TradeNameoftheentityto whom the supplics are shippedto.|
| A.14| | || ShipTo_GS| 0.1 TIN|| ShipTo GSTIN| Opsional| Sting(Length: iS}||| 36AABCT22| 23L1ZF||| | GSTIN of the entity to whom the supplies are shippedto,|
| AAS 4| | || ShipfoAd]1.) dress]|| |SaipTo Address!| Mandate| String(Mex ry length:100}||| FletNo.2, Priya ‘Towers,||| | |Address ioftheenthyto whem the supplies are shippedte|
|||||||||OunegaRoad, Srinivasa|||| iThisfieldismandatary|
||||||||||Nagar|||analy if this section tr |
|||||||||||||selected} |
| ALO| |ShigToAd| 0.1 | dress? ||| ShipTa Address? | Optional| String(Max leagth:100) ||| FiatNo. Priya Towers, || 2,|| Asdress2,ifany,ofthe entitytowhem thesupplies areshipped to |
|||||||||OmegaRead, |||||
||||||||||Srinivasa||| |
||||||||||Nagar||| |
| ALO &| |ShipTo os|| Pla| 1.4 | Ship To | Place| Mandato| String{Max ry length:1003 ||| | Bangalore||| Place (City/Fown/Village) of entity to whom the suppliesareshippedto. |
|||||||||||||(Thisfleldismandatory |
|||||||||||||only if this section is |
|||||||||||||seleated) |
| ALO| Shipfo 7 |code||| Pin| 1.7 | |ShipTa Pincode | Mandate| Number(Max ry length:6} ||| | S600]||| PINcodeafthelocation fo which the supplies are shippedta. |
|||||||||||||(Thisfield is mandatory only f this section is |
|||||||||||||selected} |
| Ai.0| ShipTo_St|1.1 &| ale_Code |||| |ShipTo Code | State| | Mandato| EuumeratedList tv || | | 29||| Code/Rtete Code (as per GSTSystem)towhichthe suppliesateshippedto. |
|||||||||||||Listpublishedandupdated |
|||||||||||||from firme fo time at |
| | | | | | || | ||||httos://anvw.icegate gov. |
in/Webappl/STATEEN
Q
{Thisfieldismandatory
only if Mus section ts
selected)
`A
Dispatch<br>1.0}<br>From:<br>328
<br>Details.9!)<br>Sr.)<br>Parameter
<br>Noes)<br>Name`
"=
mee Whi rh
rurey “FieldSpecific ations)
`ALLL
DispatchFr
<br>_]<br>
om_Name`
13
DispatchFrom Nate -
`Mandate
<br>ty`
(Thisfield is mandatory
ony # thig seotion &
`
`
AJLE 2
`
DhispatehFr
<br>
om_Addres<br>al`
3.1
`DispatchFrom
Mandato
<br>Address]<br>ry`
Vasanth
ouly if ahis section bt
Nagar
selected}
Ad. 3
`
BispatchFr
<br>
om_Addres<br>8`
0.1
`DispatchFrom
Gptional
String<br>Address2<br>(Muxlength:100)`
Vasant
Nagar
2
Add A
`
DispatehFr
<br>
om_Place`
1.1
`DispatchFrom
Mandatio
String<br>Place<br>ry<br>(Maxlength:100}`
{This field is mandatory
only ij this section is
selected}
Al] i
`
DispatchFr
<br>
om_State_<br>Code`
ini
DispatchFrom StateCode
`
Mandate<br>w`
Listpublishedandupdated
fem time to fime at
hitps://www.icegate.pov.
in/Webapp/STATE_EN
9
{Thisfield is mandatory
only if dis section Is
selected)
A.L1 4
`
DispatehFr
1.4<br>
om_Pineed<br>&`
DispatchFrom Pincode
`
Mandato<br>ry`
==> picture [450 x 627] intentionally omitted <==
==> picture [445 x 571] intentionally omitted <==
==> picture [451 x 634] intentionally omitted <==
| A13,| Document =Total. “Details!| | | | | | | | | | “| a | Ja:DocumentTotal Detaalstretutesete nib at HeaderforAnnexureAv i |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| St.|:Parameter No.|.Name|| % | | | | | | | | | | “ExplanatoryNoies thihet Aecobe rien ae |
|| TexabieV | || 1.1| FotalTaxable| | Number|| | | TG8439.35| | ‘This is the sum of ihe|
|A|alue_Total|||Value||(Mexleagth:|||14,23|||texable values of all the itemsinthedecunent.|
| 2| | 1GST_Amt Tol| | G21| Tetal[GST Amount| al| Number jength|;| 14,23| (Max| 265.56|| TotalIGSTamountforthe invoice.|
|||||||||||||Appropriatetaiesbasedon|
|||||||||||||mulewillbeapplicable. |
|||||||||||||Yor example, either of |
|||||||||||||COST& SGST/UTGATor |
|||||||||||||IGSTwillbemandatory. |
|||||||||||||As ihis is conditional |
|||||||||||||mandatory,ifismarkedas |
|||||||||||||‘apHonal’ |
|| CGST_Am| || 0.1| TotalCOST| Option| Wamber|| | (Max| 63.45| | TotalCGSTamountforthe|
|3 |Total SG8TWT GST_Amt _Total CampCes s_Amt_Tot g || O..1 04 |Amount al Tatal Option SGST/UTGS| al T Amount Total Option Compensation| al CessAmount ||length:14,23 Number length:14,2} ‘Namber length:34,2) ||| (Max OMox | §3.45 24,95 | | involed. Approprigtetaxesbasedon tulewillbeapplicable. For example, aither of CGST& SGST/UTGSTor IGSTwillbemandatory. As ihis is caditianal mandatory,irismarkedar ‘optional’ Total SGSTAITGST amountfortheinvoice. Appronrlatetaxesbasedon talewillbeapplicable.For exnmple,eitherofCOST& SGSTUTGOSTorIGSTwilt beroandatory. As it is— conditional mandatory,itismarkedas ‘optional? TotalGSTCompensation Ceesamouatfortheinveice (edvaleremaswellasnore advalorem} |
| A.B}| SteteCess| x _Amt_Tata i| A.B}| SteteCess| x _Amt_Tata i| O23 TotalState Option| Nuzchet Cess al Tength¢ 14,2) Amount| O23 TotalState Option| Nuzchet Cess al Tength¢ 14,2) Amount| O23 TotalState Option| Nuzchet Cess al Tength¢ 14,2) Amount| (Max| | (Max| | 4.45||| TotalSaxecessamountfor theinvoicefadvaloremas weilaxnon-cdvalorem}|
|---|---|---|---|---|---|---|---|---|---|---|
| 1.3.7|| Discount.| AntInvei ce_Levei| | 0.1| | InvoiceLevel| Option| Number Discount al length:14,2} Amount| (Max| || 100.00|| | ThisisDiscountAmount,if any, applicable on total invoicevalue|
| la.i3.8|| OtherCha| rgesInvol ce_Level| | 0.1| | OtherCharges| Option| Number(Mex (favoice al length: 14,2) Level}||| 200.08|| | This isOthercharges,if any, epplicable oo total involeevalue|
| A139]| RoundOf| _Amount| | 0.2| | RoundOM |Option| Namber Amount al (Maxlength:2,23||| 3124||| "Thisisroundoffaznountof| totalinvoicevalue|
| AL.| Total_Invo| 3.10| iceValue, INR.|| | 1.1| TotalInveice| Manda| Number ValueinINR| tory— | length:14,23| (Max| 745249678.5 b||| | || Thetotalvalueofinvoice includingtexes/GSTand roundedtetwedecimals Toaxinnrts,|
| ALL 341| |Total_inve| |iceValue_ FONE|| 0.1| Totalinveice| Option| Number Valuein al length:14,25 FCNR| Ovax| $8729.65||| _| | Thetotalvalineofinvoicein AdditionalCurrency|
| AA ¥)| |Paid_Amou| nt|| 6.1| PaidAmoont| Option| Number(Max al Jength:14,23| || £46340|| || ‘Pheanount,ifany,which fasbeenpaidinadvance.|
|||||||||||Ttmustberoundedte|
|||||:||||||maxtmuin2 decimals.|
| A.E3.| 43 | Ameount_D| Be || 6..1 | AmountDue| Option| Numbet(Max al length:14,2) | || 98739,50 ||| Theoutstandingamountdue forpayment.itmustbe roundedtomaximum2 |
|| || | | | | | | | decimals, |
| Ai4) = | Batchrer Details | | u |= | | | | | | | HeaderfarAnnexureAL 1,4:BatelDeimils:1.) |
| Sr. No. | |,Parameter. Name:| | | | Car 1 | “FieldSpecifi catiosis: || a| | | | ‘ExplanatoryNotes 4 Se tes ay gute |
| Al.4 wo | |BatehNu |saber | | | 1.7 | BaichNumber| Manda| String tory (MaxLength: | 26}| | 673927 | | | Certainsetofmanufacturers mayventionbatchnumber deeils. This field is |
| | | | | __ ||| || | mandatoryonlyifthis sectioniyselected} |
| A.4 2 | |Bate Exp| |ity,Date || 6.1 | BatchExpiry| Option| String Date al (DUMMIVYYY) || | 2VEL2012 | | |ExpiryDateoftheBatch,if any ||
| A.L4| Warranty 3| Bate || |G1 || WarrantyDate Optlor| Siting al (OD/MMIYYYY) || | 2U1TL2619 | | | WarrantydatefortheHem, ifany. |
==> picture [453 x 114] intentionally omitted <==
Schema
(Version1.1)
Sr No NO
. Epenaks saneof `
<br>thefied
`
Cardi nality uu Lf > O.an/
A abet Descriptionof thefield
“Whethe r Mandat aet a Optiona
: Technical FieldSpecification gene)
LaeNeel: oats Valueof thefield
An}
`
`
1
j.
`
Basic`
1.1
Mandat
Deivils
:
ory
10
`
Versien`
La
Wersien Number
Mandate ry
String(Max. Lengih:6)
i
`
`
1.1
`
IRN`
Ld
iivaice Reference Humber
`Mandato
<br>ry`
String(Length:64)
229
However,thesupplierwill
not_bepopulatingthis
field,
Theregistrationrequesimay
not have this field
populated.
The invoice Registration
Portal(EF} will generate
thisTRINandrespondtethe
registrationrequest,
eqnyeiceisvaldonlywhen
BthastheIRN.Hence,thisis
markedasmandatoryGeld.
12
`
SupplyTy
<br>pe_Code`
i.1
Codefor SupplyType
`Mandata
EnumeratedList<br>
ty`
MP
Bik:BusinesstoBusiness
WPFEXP
`WOPRDE
32C:BusinesstoConswner`
RP
SEZWP:ToSEZwitht
Payinent
SEZWOP:ToSEZwithout
Payment
EXPWP:Exportwith
Payment
EXPWOP:Exportwithout
Payment
DEXP:DeemedExport
13
`
Demaeat_
<br>Type_Code`
3.
Cade forDocument Type
`Mandate
EaumeratedList<br>
ry`
CRNforCreditNote,
==> picture [424 x 555] intentionally omitted <==
==> picture [430 x 584] intentionally omitted <==
==> picture [429 x 550] intentionally omitted <==
==> picture [430 x 576] intentionally omitted <==
==> picture [149 x 11] intentionally omitted <==
|| §8| |Recipient| _Pincede| 3.1| RecipientPIN| Optional| Nember(engi6)| Code| RecipientPIN| Optional| Nember(engi6)| Code| RecipientPIN| Optional| Nember(engi6)| Code| 360002 PINcodeoftheRecipient jocality.| 360002 PINcodeoftheRecipient jocality.|
|---|---|---|---|---|---|---|---|---|
|||||||||incaseofexport,Pincode|
|||||||||neednotbsmentioned.|
|| 5.10| |Conatry_€| ode_of_Ex port| 6.1| CouryCode| Optional| ofExport|| EnumeratedList|AN|Codeafcounityofexport asperSO3166-1aipha-Z/ IndianCustomsBDI system,|
|||||||||Listpublishedandepdated|
|||||||||fromtimetotimeat|
|||||||||hitps://Wwwrw.icegate.gov.1|
|||||||||n/Webappl/COUNTRY|
|||||||||ENO|
|| 4.41| |Reclpient_| Phone| 9.1| Recipient Phone| Optional| | Sting(Max length:123 || 80022932| 3| Contactouniberofthe Recipient|
|| 4.12| |Revipient_¢| mailTE| G..8| Recipient¢- mail 1G| Optional| | Séing(Max length:100)| billine@x| ¥z.e0R)| e-uaii[oftheRecipient, esporREGEX(Regular Expressions}pater|
|| 6,| Payee Informatio n| 0.1|;| Optiona 1|| f| Reader for Payee Information |
| | 64 | Payee_Nam| e | 0.4 | FayeeName | Optional| | String(Max lengt:100) | RaroeshK | | Nameofthepersontowhom paymentistobemade |
| | 62 | PayeeBan| kA ecnuzt_Mu | 0.1 | PayeeBank Account Number | Optional| | | String(Max length:#8) | 386856474| B68 | BankAccountNumberof Payee |
| | 63 | miber |Mede_of P| ayment | 0.3 | Modeof Payment | Optional| | String(Mex length:13} | Direct ‘Trensfer | MadeofFayrent: Cash/CredivDirectTransfer ate, |
|| 64 | Bank _Brarch© ode | o.1 | Bank BranchCode | Optional| | String(Max lengths)1) | SHING876| 543 | ludianFinancialSystem Code(F&C)ofPayee's BankBranch |
| | &45 | |Bayment_T) errs | 0.1 | Payment ‘Terms | Opeional| | String(Mex jength:108) | Text | TermsofPayment,ifany, withtheRecipientcanbe provided. |
| | 6.6 | Payment_In| struction | 0.1 | Payment instruction | Optienal| | Sting(Max feng:100) | Taxt | |Instruction,ifany, regardingpaymentcanbe provided |
| | 6.7 | |Credit_Tra asfer_Term | |G. | |Credit Transfer | Options!| | String(Max lenge:1} | Text | Termstospecifycredit transferpayments, |
| | | | 6.8 | 5 DirectDeb| 0.1 it_Terms || Termes DirectDebit Terms | Optional| String(Ma xlength: }00} || Text | “Ferms,ifany,tospecifya directdebit. |
| 69| |CreditDey| 8| G1|| CreditDays| Optional| Numeric(Max lengih:4}| Optional| Numeric(Max lengih:4}| 30|| ‘Namberofdayswithin whichpaymentisdue.||
|---|---|---|---|---|---|---|---|---|---|---|
| h| Delivery?| nformeation| 6.1||| Optiona t|| | | Header for Delivery Information||
| 23.| |ShipFo_D| etails| 0.4| |SkipTo Detatis|| Optional| Rejor| A1.0|| Detailsaflocationto whichthesupplyhastobe delivered.||
| 72| |Bispatch F) rom_Detail s| G1| | Dispatch FromDetails| Optional| Refor| A 1.1| | Detailsoflocationfram whereSupptyhes10be dispatched,| |
| &| haivoire Let| io| ||| Man datory|||| HeaderforInvoiceItem Details||
||Bétails||||||||i||
| 8.4| Htem_Dist| faa| || femList| Mandar ary| Refer| AJ.2| | Providesinformationabout vie goods end services dainginvelcad.| |
| 9.| Document:| 1.1 ‘Fotal|| |:| Man datory| f| 3| | HeaderforBoeument TataDetails. -| |
| 2| |Docwment_| id fatal_Deia|| | Document TotalDetails| Mandar |ory| Refer| A1.3| | BDetatisafdocumenttotal inciudingfaxes,| |
| | its| | | | | | | | | |
| 10. | |Extra Informatio | 0.1 | | | Option al | | | ©_|| HeaderforExtra Information | |
||n |||||||| ||
| 10.1 | |Tax_Schem|1.1 e || | TaxScheme.| Mandat ory | |Sting {Max length:103 | GST | | Tospecifythetavlevy applicable~ OST(Thar fieldi mandataryauntyif thissectionisselected) | |
| 10.2 | |Remarks |.] | | Remarks| Optional | |String {Max length:100) | Newbatch ltems sebroitted || Atextualnofe thatgives unstructured information that is relevant to the ||
||||||||||Inveice as a whole 4g, ||
||||||||||reasonsforanycorrection ||
||||||||||orassignmentnoteincase ||
||||||||||theinvoicehasbeen ||
||||||||||factoredcic. |||
| 103| |PorCode | |0.1 | | | PortCode| Optional | |EnumeratedList | |Alpha qrameric || Incaseofexporlsupply to SEZ, port sede can be | |
||||||||||mentioned as ter Indian ||
||||||||||Customs EDI System ||
||||||||||(ICES), ifapplicable and ||
||||||||||avaliable af the time of ||
||||||||||reportinge-invaice. ||
||||||||||Listspublishedandupdated ||
||||||||||from timeiatimeatbelow ||
||||||||||URLs: ||
| | | | || | | ||EDIPortCodes: ||
https://www.icegate.gov.
in/Webappl/LOCATION
BNO
Mon-ED)PortCodes:
https://www.icegate. gov.
in/Webappl/nonlocation
10.4
`
Shipping<br>_B
6.1<br>alNumber`
`ShippingBEL
<br>Number`
`Cptional
System GCES) can he
mentioned, if applicable
antlavailableaithetimeof
reportingeinvoice.
10,5
`
Shipping<br>B
0.1<br>ilDate`
`ShippingBill
<br>Date`
`Optional
iG6
`
ExpertDut
4.3<br>y¥Amount`
ExportDuty Amount
`Optional
`
30.7
`
Supplier_C
@..1<br>atOptRe<br>fond`
`SupplierCan
<br>OptRefund`
`Opilonal
optionofclaimingrefundor
no _
10.8
`
EOOM_GS
0.1<br>TIN`
`eCommerce
<br>Gperator’s<br>GSTIN`
`Optionel
i}.
`
Additional
0.0<br>_Supparti`
‘Optiona 1
ngDocu
ents
£3.)
`
Additional
G.3<br>Supportin<br>gDocume<br>mis_URL`
Additional Supporting Documents URL
`Optional
`
11.2
`
Additional,
0.3<br>Supperting<br>_Document<br>5bases`
`AdditionalSup
<br>porting<br>Bocumentin<br>basetid`
`Optional
11.3
`
Additional
6..]<br>Informetion`
Additonal Information
`Optional
`
Bie,
theSupplier-Recipient
transaction¢.g.CEN,trade-
specificinformation,Drug
LicenceReg,No.. FOBACIFete.
12,
`E-wayBIB
ft<br>Details`
Ooptiona `
<br>I`
| 12.4| |Transporter| 0.1 JD| |Transporter| 0.1 JD| "Transporter iD| Qetien| al| Qetien| al| Sering(Length: 15}| JOAADFV7S| BICIZO| JOAADFV7S| BICIZO| Registration/ Enrolment Numberofthetransporter||
|---|---|---|---|---|---|---|---|---|---|---|
||||||||||{Thisfieldtsrequired||
||||||||||Part-AofB-waybillhaste||
||||||||||hepenerated}||
| 12.2| |Trans_Mod| 6.1 &|| |Modeof ‘Transporiation| Optional||| EnumeratedList| |W234|| Optionicbeprovidedbased onmadeoftransport avaitableon¢-WayBill||
||||||||||Portal||
||||||||||1forRead,||
||||||||||2forRail,||
||||||||||3forAin||
||||||||||4farShip||
||||||||||{Thisfieidisrequiredif||
||||||||||Part-Bofe-wapbillisalso||
||||||||||tohegenerated}||
| 12.3| |Trans_Dista| 1.7 nee|| |Distanceof Mardata| Number(Max Transportation| ry length:4)|||| 208| | DistanceofTraniportation {Thisfieldismandatory||
||||||||||oniyifthissectionie||
||||||||||selected) ||
| 12.4| || Transporter| G1 _Naeme| |Transporter Name| Optional| String(Max length:100) ||| Sphurthi Transporters || NameoftheTransporter ||
| 12. | | | Trans_Doc| @.i _Na. | |Transport Document Number | Optional| Sting(Max Tengih:15} ||| As4/746 || TransportDocument ‘Nerber (Thisflelda mandatoryif | |
||||||||||modeofTransportisRait ||
||||||||||orAirorShip) ||
| 2.6 | |‘FrangDoe| 6.1 _Date || Transport Document | | Optional| String (BDMMAYYYY) || 2HGN2019=|DateofTransport document. ||| |
||||Date ||||||(ThisReidismandatoryif ||
||||||||||modeofTransporttsRail ||
||||||||||orAitorShip) ||
| 12.7 | | | VehicleNo| 6.1, | Vehicle Number | | Optional| String(Max. Fengih:20) || KALZKAI23| VehicleRegistration 4or Nureber KARKIZM or {Thisfieldismandatoryif ||| |
||||||||KAIZ3456| modeafTransportisRoad) ||||
||||||||or |KARTG34 | ||
| 128| | | VehicleTy| 6.1 pe | |VehicleType| || Optional| EnumerationList || OFR || Tomentionnatureof vehicle: | |
||||||||||©:Over-Dimensional ||
||||||||||Cargo ||
||||||||||R:Regalar ||
||||||||||(Titsfieldismandataryif ||
||||||||||Papt-Bofe-vweyhillisalse ||
| | | | | | | | | ||fobegenerated} || |
88(68)
—
weayayl
glottal
(ei26Hue
2074
`
aio`
ShinTa Details
0.1
Optiona '
HeaderforAnnexure A 1.0:ShipToDetatis
`Sr.
Parameter
<br>No.<br>Name`
Cardi) nallty
`Description
`
Whethe r optional
Rintg Specifications
ar
manidat
ory
=
`AO
ShipTebe
<br>A<br>palName`
b3
Ship Name
`TeLegal
Mandate
String<br> <br>ry<br>(MaxJength:100)`
(Thisfieldismandatory
only if this section
&
selected)
A1.6 2
`
ShipToTra
<br>de_Name`
G..4
Ship `ToTrade
<br>Name`
Optional
`
ALG 3
`
ShipTs_G5
<br>FIN`
0.4
ShipTo GSTIN
Optional
`
Serieg(Length:<br>13)`
AAG 4
`
ShipTo_Ad
<br>dress!`
1..!
ShipTo Address}
Mandate ry
`
String(Max<br>lengih:100)`
OrmegaRead,
Srinivasa
{Thisfieldismandatory
Nagar
only if this section
is
/
selected)
`
AO<br>3`
`
ShipToAd
<br>
dress?`
6.3
ShipTo Address?
Optional
`
<br>
`
OmegaRoad, Srinivasa ‘Nagar
AG &
`
ShipToPla
<br>ge`
1.1
Ship
`ToPlace
`
`Mandato
<br>ry`
iThtsfeldismandatary
only if this section
is
selected)
ALO 4
`
ShinToFie
<br>code`
1.3
ShipTo FPincode
Mandate ry
`
Nhuomber(Max<br>fength:6)`
{Thisfield is mandatory
only if this section
is
selected}
Ai &
`
ShipToSt]<br>
ate_Code`
1.2
`ShipToState
Mandato
EnumeratedList<br>Code<br>Y<br>
`
Listpublishedandupdated
from dme to fime
at
httpsw//www.icegate.goy.
infWebappl/STATE_EN
Q
(Thisfetdismandatory
ony if ihis section &
selected)
`A
Tsispatch<br>L3
From<br>Detaits<br>Sr.
Parameter
<br>No.<br>Name`
a4 Cardi) nality
Opticnal `Description
Whethe<br>r<br>mandat`
oryor
optional
`A,1.1
DispatehFr
<br>l<br>om_Name`
1.1
`DispatchFrom
Mandate
<br>Nanre<br>ry`
(This field is mandatory
only if thiy section ix
selected}
`AJ.
DispatchFr
<br>om_Addres<br>si`
1.1
BispatchFrom Address}
`
Maridate
<br>xy`
‘Nagar
selected}
`ALE
DispatehFr
<br>om_Addres<br>82`
G1
DispatchFrem Address?
`
Optional
String<br>(Max`
Yasanth
Nager
`
ALR
`
DispatchFr
<br>om_Place`
1.1
DispatchFrom Place
`
Mandato
Sirimg<br>ry<br>(Max`
(Thisfleld is mandatory
only if dhis section is
selected?
AL.1
`
BispatchFr<br>ontState<br>Code`
JI
`PuspatchFrom
Mandato
BoumeratedList<br>StateCode<br>ry`
Listpublishedandupdated
from fime to time at
https://www.icepatc.pov.
in/Webappl/STATEEN
oO
(Thisfield is mandatory
only if iis section is
selected
ALLL
`
DispatchFr
1.1<br>on_Pinced<br>8`
`PispatchFrom
Mandate<br>Fincode<br>Ty<br>:`
`
==> picture [427 x 572] intentionally omitted <==
==> picture [408 x 519] intentionally omitted <==
| Ai2.| 27]| CompCess|0.1 _Amt_Nonw _Ad_Valer em| CompCess|0.1 _Amt_Nonw _Ad_Valer em| Compensation| Optional| CossAmount, ‘Nonad valoreni| Compensation| Optional| CossAmount, ‘Nonad valoreni| Number (Maxlength:12,2}| 23.00| GST Compensation Cess amount,computed on the |basisotherthanvalveof tern fie. specifie cess amountcomputedbasedort|
|---|---|---|---|---|---|---|---|
||||||||quantity,numberetc.)|
| Al2.| a Al2.| 23| StateCess| 0.1 _Rate_ady alorem StateCess| 0.3 _Amt_Ad. Valorem|| StateCess Rave,Ad Valorem StateCess Armour, advalorem| Gptional| Number (Maxlength:3,3} Optional| Number (Max length:12,23|| La% 43.96| Ad valevem Rate of State/UTCesa,applicable, if any State/UTCossamouni,ad valorem(basedonvalueof theitemt)|
| AL.2.| 24| StateCess _Art_Non _Ad_Valor emt| |0.3| StateCess Amount, Hott ad valerie| Optional| Number {Max length:12,2)| 12.00| StaieAJTCessamount, computedonthebasisother thanvalueofitemfie, specificcessamount computedbasedon|
||||||||quantity,numbarete.)|
| AL.2| 2s| OtherChar ges_ItemL | |0.3 | OtherCharges| Optional| Number {itemlevel {Maxlength:12,2)||| BIOS| Atryothercharges applicableaiitemlevel.|
||evel||||||Thesethaynotbepartof|
||||||||taxablevalue,c.g.incaseof|
||||||||Threagentreimbursement.|
| AJW2| 26| Purchase _O|0.1 |rder_Line_|| Purchase OrderLine| (Optional| String(Max length:50}|| W6/ABC/Gi| |Reference of Purchase OrderLine|
||Reference | | Reference | | |||
| A..2| 27) | IterTotal |_Ame | |1-5 | temTotal Aupount | Mandata| Number ry (Maxlength:12.2) || 5000 | Thejtem total value that includesalltaxes,cesses,ay wellasothercharges. |
| | | | | | | |However, this valor |
| | | | | | | |exchidesdiscount,ifany. |
| A1.2| 28 | OriginCou |ntryCode | |0.1 | Codeof Countryof Origin | Optional| EnumeratedList || DZ | Thisistospecifycountryof origin of the item, 29, mobilephonesoldinIndie could bemanufactured in |
| | | | | | | |othercountry; |
| | | | | | | |Codeofcountryofexportas |
| | | | | | | |perISQ3166-1alpha-2 / |
| | | | | | | |tidianCustomsED]system |
| | | | | | | |(ICES). |
| | | | | | | |Listpublishedandupdated |
| | | | | | | |from time to time at |
| | || | | | |https://wwow.icegale.2oy.i |
| | || | | | |n/Webappl/COUNTRY |
| | || | | | |EN |
| AZ go | |UniqueSe rial_Numo cad | |0.2 | UnigueSerial Number | |Optional| String (Max length:20} || $53 | Serialsuber,incaseof eachitershavinga unigae auraber |
| ALi.| ProductAt 36| dibute_Det| Dn ||| Optional | | ReferALS | | Afttibutedetailsofproduct |
| |ails | | | | | | |
==> picture [413 x 524] intentionally omitted <==
ase(M4)
Te
eVIST
eVIST
S,Reviaseg
arrest
2021
`Awl3
<br>4`
Btate_Cess _Armt_Tota i
`
G7`
‘FotalState Coss Amount
`Option
<br>al`
Number Tenet: 14,2}
aia
`Biscount_
<br>Amtinvoi<br>ce_Level`
0..1
InvoiceLevel Piscount Amount
`
`
`Option
<br>a`
Number length:14,23
`(A1,3.8
`
Other_Cha taes_Invei te_Level
`
`
0.3
OtherCharges: OGnvoice Level)
`Option
Number(Max<br>al<br>length:14,2}`
A139]
RoundOF _Amount
`
`
9.3
RoundOF Amount
`Option
Number<br>al<br>fitaxlenath:2,7}`
`A.t,
<br>3.10
`
Totalinvo iceWaine_ INR
`
`
1
TotalInvoice ValuefaINR
`
<br>
`
`AA.
<br>3.44
`
Totalinve iceValuc_
`
`
0.)
TotalInvoice Valoein
`
Option
Number<br>al<br>jength:14.2}`
AAA) 12
FONE Paid_Amou) at
0.1
FCNE PaidAmount
`
Option
Number(Max<br>al<br>length:14,2}`
itmustbereundedfo
maxinnum2 decisnals.
`A133.
Amount_D<br>13<br>Ue`
`
`
0.1
AmountDee
`
`
`Option
Number(Max<br>#<br>length:14,2}`
decimals.
`ALA
Batch<br>Detaiis`
01
Optio nal
`Sr.
Parameter<br>No.<br>Name`
`
<br>
.)`
`Cardi
<br>nality`
Deseription
`
<br>;<br>
atory
or
option
al
`A.L4
BatchNu<br>
<br>mber`
`
`
74
BatehNember
`
Manda
String<br>tory<br>{MaxLength:`
mandatoryoniytfthis
sectionitselected}
A.L4 Bateh_Exp `2
fy_Date`
`
`
G3
BatchExpiry Date
`
`
Option al
`
ALA a
`
Warranty<br>Bate`
`
@.J`
`WarrantyDate
Gption<br>al`
`
==> picture [416 x 180] intentionally omitted <==
