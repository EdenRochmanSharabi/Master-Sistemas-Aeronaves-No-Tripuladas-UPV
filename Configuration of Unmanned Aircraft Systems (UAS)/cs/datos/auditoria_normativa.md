# Auditoria de cs/datos/normativa_cs.csv

Fecha de la auditoria: 2026-12-13. Copia previa: `before_B1.csv` (scratchpad de la sesion).
Metodo: se descargo de nuevo cada fuente (EUR-Lex por negociacion de contenido en
`publications.europa.eu/resource/celex/...`; PDF de EASA y JARUS) y se convirtio a texto
(`pdftotext`, `textutil`). Cada fragmento entre comillas de `contenido_relevante` se busco en el texto
de la fuente con un script; los que no coincidian se revisaron a mano. Casi siempre la diferencia
venia de las comillas tipograficas de EUR-Lex (‘certified’), de la maquetacion a dos columnas o de
formulas que en el PDF son imagenes.

Resumen: **61 filas auditadas**: 51 verificadas, 7 corregidas y 3 dudosas o confirmadas solo en
parte. Ademas se revisaron las referencias de P01 a P09 y se anadieron 16 filas nuevas (G01 a G16).

## Verificadas (fuente abierta; titulo, version, fecha y frase coinciden)

| id | fuente abierta | frase textual comprobada en la fuente |
|---|---|---|
| R01 | CELEX 32018R1139 | ‘unmanned aircraft’ means any aircraft operating or designed to operate autonomously or to be piloted remotely without a pilot on board; Art. 56 'Compliance of unmanned aircraft'; 'Done at Strasbourg, 4 July 2018' |
| R02 | CELEX 32018R1139 | Art. 76(3) 'issue certification specifications and other detailed specifications, acceptable means of compliance and guidance material' |
| R04 | CELEX 32024R1108 | '(d) it is intended to be used in the ‘specific’ category ... that the risk of the operation cannot be adequately mitigated without the certification of the UAS.'; 1a 'permit to fly'; 'It shall apply from 1 May 2025.'; 'Done at Brussels, 13 March 2024' |
| R05 | CELEX 32019R0945 (Art. 3) | ‘maximum take-off mass’ (‘MTOM’) means the maximum UA mass, including payload and fuel, as defined by the manufacturer or the builder, at which the UA can be operated |
| R06 | CELEX 32019R0947 | '1. Operations shall be classified as UAS operations in the ‘certified’ category only where ... (a) the UAS is certified pursuant to points (a), (b) and (c) of paragraph 1 of Article 40'; 2024/1110 no modifica el art. 6 |
| R07 | CELEX 32019R0947 | '3. UAS operations in the ‘certified’ category shall be subject to the applicable operational requirements laid down in Implementing Regulation (EU) No 923/2012 and Commission Regulations (EU) No 965/2012 and (EU) No 1332/2011.' |
| R08 | CELEX 32019R0947 | ‘autonomous operation’ means an operation during which an unmanned aircraft operates without the remote pilot being able to intervene |
| R09 | CELEX 32024R1110 | '(27) “C2 link” means the data link between the UA and the CMU for the purpose of managing the flight'; considerando (8) 'Opinion No 03/2023'; 'Annex I, point (2) shall apply from 22 February 2026'. Nota: la definicion (26) sigue con 'as defined in point (32) of Article 3 of Regulation (EU) 2018/1139' (el CSV la corta sin puntos suspensivos) |
| R10 | CELEX 32024R1108 | 21.B.75(a) 'The Agency shall prescribe special detailed technical specifications, named ‘special conditions’, for a product, a UAS or a CMU'; 21.B.80 'The type-certification basis shall consist of:' |
| R11 | CELEX 32012R0748 | '21.A.16B Special conditions (a) The Agency shall prescribe special detailed technical specifications, named special conditions'; 'Done at Brussels, 3 August 2012' |
| R13 | pagina EAR UAS (via web-fetch) | 'Revision from June 2026'; 'Publication Date: 30/06/2026'; 'ED Decision 2025/018/R published on 29 September 2025 ... SORA 2.5' |
| E01 | PDF SC Light-UAS Medium Risk 01 | portada 'Issue : 01 Date : 17 December 2020 Final'; '(2) with MTOMs not exceeding 600 kg'; 'such as UA operated autonomously'; 'The JARUS CS-UAS and EASA SC VTOL are both based on CS 23 Amendment 5' |
| E02 | idem | indice: 'SUBPART A – GENERAL ... SUBPART G – REMOTE CREW INTERFACE AND OTHER INFORMATION; SUBPART H – C2 LINK' |
| E03-E11 | idem | todas las citas encontradas literalmente (p. ej. 2235 '(a) The structure must be shown not to fail throughout the limit flight envelope'; 2625 '(b) The Instructions for Continued Airworthiness must contain a Section titled ‘Airworthiness limitations’') |
| E12 | PDF SC Light-UAS High Risk 01 | 'Issue : 01 Date : 22 December 2021 Final'; 'applicable to SAIL V and VI' |
| E13 | PDF MOC Light-UAS High Risk.2510-01 | 'Issue : 01 Date : 11 February 2025 Final'; tabla 1 'SAIL VI ≤ 10-4 ≤ 10-6 ≤ 10-8 FDAL D FDAL C FDAL B'; 'Note 2: No single failure shall result in a catastrophic failure condition.' Nota: el listado web lo fecha el 08 Jul 2024; se mantiene la fecha de la portada del PDF |
| E14 | pagina EASA Light-UAS (via web-fetch) | '05 May 2022 ... MOC Light-UAS.2511-01 - Issue 01'; '26 May 2022 ... FTB MOC SC Light-UAS'; 2405, 2410 y 2615 '11 Aug 2023'; 2512 '15 May 2024'; ruido '11 Sep 2023' |
| E17 | PDF CS-23 Amdt 6 | 'SUBPART G — FLIGHT CREW INTERFACE AND OTHER INFORMATION'; el texto no contiene 'Book 1' ni 'Book 2'. Confirma la nomenclatura de la Subpart G de la CS propuesta |
| E18, E19, E21-E25 | PDF CS-23 Amdt 6 | portada 'CS-23 Amendment 6 / AMC & GM to CS-23 Issue 5 13 April 2026', 'ED Decision 2026/003/R'; 2230 'multiplied by a 1.5 factor of safety'; 2625 '(c) ... Section titled ‘Airworthiness limitations’' |
| E29 | PDF 1687 (CS-VLA) | 'with a Maximum Certificated Take-off Weight of not more than 750 kg'; 'a factor of safety of 1·5 must be used'; 337 '3·8' / '-1·5'. Nota: el PDF es la edicion inicial (Decision 2003/18/RM, 14/11/2003); no se abrio Amdt 1 |
| J01-J05 | PDF CS-LUAS | 'Edition Number: 0.3 Edition Date: 09.11.2016 Final'; 337 '2.1 + 10900/(W+4536)'; 1309(b)(1) literal. Aviso del documento: 'no copy-paste is allowed without JARUS’s permission' (relevante si la CS copia texto de CS-LUAS) |
| J06 | PDF CS-LURS | 'Version 1.0 30-10-2013'; 'BOOK 1 AIRWORTHINESS CODE BOOK 2 ACCEPTABLE MEANS OF ...' |
| J07 | PDF CS-UAS | 'Edition Number : 1.0 Edition Date : 6. September 2019'; 'CS-UAS is intended to be used for the “Certified” category but some or all may also be used for the “Specific” category'; Subpart H 'ANCILLARY SYSTEMS' |
| J08 | PDF CS-UAS Annex B MSO | 'Edition Number : 1.0 Edition Date : 13 March 2024 Status : RELEASE' |
| J09 | PDF SORA 2.5 | 'JAR-DEL-SRM-SORA-MB-2.5 ... Edition Date 13.05.2024'; 'A final GRC higher than 7 is out of the scope of SORA' |
| J10 | PDF AMC RPAS.1309 | 'JARUS AMC RPAS.1309 Issue 2 - November 2015' |
| J11 | PDF RLP | 'Edition: V1.0', '01/05/2016' (la frase citada procede de Light-UAS.2715, tambien verificada) |
| M01-M03 | CELEX 32024R1107 | ‘maintenance’ means any one or a combination of the following activities: overhaul, repair, inspection, replacement, modification or defect rectification ...; ML.UAS.302 '(f) ... shall be reviewed at least annually'; 'point CAO.UAS.102 ... shall apply from 22 February 2026' |
| M04 | CELEX 32024R1109 | 'It shall apply from 1 May 2025.'; 'Done at Brussels, 10 April 2024' |
| F03 | govinfo FR 2022-05608 | 'maximum gross takeoff weight of 53 pounds.'; 'up to a ratio of 20 UA to 1 pilot'; 'no failures that result in a loss of flight, loss of control, loss of containment, or emergency landing outside the operator’s recovery area.' |
| S01 | store.astm.org/f3298-19 | '1.1 This specification covers the airworthiness requirements for the design of light unmanned aircraft systems.' |

## Corregidas

| id | que estaba mal | correccion y frase de la fuente |
|---|---|---|
| R03 | la letra (d) del art. 40(1) original estaba parafraseada entre comillas ('[and] the risk ...') | sustituida por el texto literal: '(d) it is used in the ‘specific’ category of operations defined in Article 5 of Implementing Regulation (EU) 2019/947 and the operational authorisation issued by the competent authority, following a risk assessment provided for in Article 11 ..., considers that the risk of the operation cannot be adequately mitigated without the certification of the UAS.' |
| E20 | atribuia a un solo AMC2 la lista 23.321, 23.333, 23.335, 23.337 | en el PDF, AMC2 23.2200 = '23.321(b), (c) ... 23.333(a), (b), (d) ... 23.335 ... 23.337 ... 23.341 Gust load factors' y AMC2 23.2215 = '23.333(c) Flight envelope' (la envolvente de rafaga) |
| E26, E27, E28 | fuente = EAR CS-23 (downloads/47182), version 'EAR Jun 2018': no se pudo abrir (pasa de 10 MB y EASA bloquea la descarga automatica) | se cambia la fuente al PDF abierto 'CS-23 Amendment 4' ('Annex to ED Decision 2015/018/R', '15 July 2015'), con la fecha y el titulo de su portada. Las tres citas (23.333(b)/(c), 23.337, 23.341) coinciden con ese texto |
| P02 | 'E16-E19 (CS 23.2100-2170)': E16-E19 no extractan 23.2100-2170 (solo 2000/2005, estructura, 2010, 2110) | aclarado en la propia fila |
| P03 | no citaba las filas nuevas de rafaga | anade la referencia a G01-G16 |

## Dudosas o solo confirmadas en parte (se mantienen como estaban)

| id | que no se pudo confirmar | lo que se reviso |
|---|---|---|
| R12 | la fecha exacta 2025-11-28 | la pagina de EASA (via web-fetch) solo dice 'Revision from November 2025 — Available in pdf & XML format'; no se encontro el dia en la parte leida |
| E16 | 'publicado 15 Apr 2026' y 'The file was replaced on 05/05/2026' (datos de la pagina web) | el contenido del PDF si se verifico (portada del 13 April 2026, 23.2000/2005 literales); la pagina de CS-23 de EASA no se pudo abrir (404 en la URL probada y bloqueo antibots) |
| S07 | titulo y edicion de ASTM F3264-24 | verificados en CS-23 Amdt 6 (AMC1) los nombres 'ASTM F44 F3264' y 'F3116/F3116M-24'; la pagina del store de F3116/F3116M-24 se abrio (G07), la de F3264-24 no se consulto |

## No auditadas en esta pasada (menor riesgo; se mantienen sin cambios)
E15, E30-E43 (CS-LSA, CS-22, SC-VTOL, CS-27, CS-VLR: las paginas y PDF de EASA no se pueden descargar sin web-fetch), F01, F02, F04-F07, S02-S06, S08, S09, M05 y D01-D06.

## P01-P09 (filas 'propuesta (tabla punto 7)')
Con un script se extrajeron todos los id citados (Rxx, Exx, Jxx, ...) y se comprobo que existen
en el CSV. Todos existen. El unico falso positivo es 'A27' en P08, que es el parrafo A27.1-A27.4 de
CS-27 y no un id. La nomenclatura de la Subpart G de P07 ('Flight crew interface and other
information') coincide con el indice de CS-23 Amdt 6. Se corrigieron P02 y P03 (ver arriba).

## Filas anadidas (G01-G16): cargas por rafaga y envolvente de vuelo
Todas con la fuente abierta y la frase literal:
- G01 a G04: CS-23 Amdt 4, CS 23.333(c), 23.335, 23.341 (+ AMC 23.341(b)), 23.301/303/305/321.
- G05 y G06: CS-23 Amdt 6, CS 23.2200, 23.2210 y 23.2215 con sus listas AMC1/AMC2/AMC3.
- G07: ASTM F3116/F3116M-24 (alcance; el texto es de pago).
- G08: CS-VLA 333(c), 335(a), 341 y 337 (version SI de la formula).
- G09: SC Light-UAS 2000(b) y 2235. Comprobado que no existe 'Light-UAS.2230' ni ningun requisito de rafaga en la SC.
- G10 a G12: CS-LUAS.333, 335, 341 + AMC LUAS.341 (la formula es una imagen en el PDF y se leyo de la imagen extraida), 301/303/305/321.
- G13 y G14: CS-UAS.2215, 2230, GM-UAS.2200(c) (credito por proteccion de envolvente), 2102 y GM-UAS.2005 (viento).
- G15: FAA Wingcopter D&R.300(b)(9) 'Wind' y la respuesta de la FAA sobre 'low-level wind shear (LLWS), microburst, and extreme mechanical turbulence'.
- G16: ASTM F3298-19, resumen y 1.3 (cubre 'structure (loads, flight loads, limit load factors, design airspeeds)').

Buscado sin encontrar texto normativo: un requisito numerico de cizalladura o turbulencia a baja altura para
UAS en JARUS (CS-LUAS, CS-UAS, SORA 2.5) o en la SC Light-UAS. Solo hay limitaciones de viento (GM-UAS.2005)
y la demostracion en vuelo de la FAA (G15).
