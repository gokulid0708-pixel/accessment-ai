"""Seed data for ACCESSMATE AI.

Honesty & Verification Policy:
- All entries link to genuine official Indian / Tamil Nadu public portals.
- Where exact fees, income thresholds, or processing times vary by state/year or
  cannot be live-verified without an authorized government feed, records are
  explicitly labelled as guidance/sample references and direct users to confirm
  on the official portal.
- No fake government application numbers or fake approval guarantees exist.
"""

from __future__ import annotations

from typing import Any

SERVICE_CATEGORIES: list[dict[str, Any]] = [
    {
        "id": "identity",
        "label": {"en": "Identity Services", "ta": "அடையாள சேவைகள்", "hi": "पहचान सेवाएँ"},
        "description": {
            "en": "Address updates and identity document guidance.",
            "ta": "முகவரி புதுப்பிப்பு மற்றும் அடையாள ஆவண வழிகாட்டல்.",
            "hi": "पता अपडेट और पहचान दस्तावेज़ मार्गदर्शन।",
        },
        "icon": "IdCard",
    },
    {
        "id": "education",
        "label": {"en": "Education & Scholarships", "ta": "கல்வி & உதவித்தொகை", "hi": "शिक्षा और छात्रवृत्ति"},
        "description": {
            "en": "Student scholarship portals and document checklists.",
            "ta": "மாணவர் உதவித்தொகை இணையதளங்கள் மற்றும் ஆவண பட்டியல்கள்.",
            "hi": "छात्र छात्रवृत्ति पोर्टल और दस्तावेज़ चेकलिस्ट।",
        },
        "icon": "GraduationCap",
    },
    {
        "id": "certificates",
        "label": {"en": "Personal Certificates", "ta": "தனிப்பட்ட சான்றிதழ்கள்", "hi": "व्यक्तिगत प्रमाण पत्र"},
        "description": {
            "en": "Income, community, and residence certificate guidance.",
            "ta": "வருமானம், சாதி மற்றும் இருப்பிட சான்றிதழ் வழிகாட்டல்.",
            "hi": "आय, जाति और निवास प्रमाण पत्र मार्गदर्शन।",
        },
        "icon": "FileBadge",
    },
    {
        "id": "employment",
        "label": {"en": "Employment Services", "ta": "வேலைவாய்ப்பு சேவைகள்", "hi": "रोजगार सेवाएँ"},
        "description": {
            "en": "Public employment exchange registration and renewal.",
            "ta": "வேலைவாய்ப்பு அலுவலக பதிவு மற்றும் புதுப்பித்தல்.",
            "hi": "रोजगार कार्यालय पंजीकरण और नवीनीकरण।",
        },
        "icon": "Briefcase",
    },
    {
        "id": "agriculture",
        "label": {"en": "Agriculture Services", "ta": "விவசாய சேவைகள்", "hi": "कृषि सेवाएँ"},
        "description": {
            "en": "Farmer support schemes and land record preparation.",
            "ta": "விவசாயி ஆதரவு திட்டங்கள் மற்றும் நில ஆவண தயாரிப்பு.",
            "hi": "किसान सहायता योजनाएँ और भूमि अभिलेख तैयारी।",
        },
        "icon": "Sprout",
    },
    {
        "id": "welfare",
        "label": {"en": "Social Welfare", "ta": "சமூக நலன்", "hi": "सामाजिक कल्याण"},
        "description": {
            "en": "Senior citizen pension and social security guidance.",
            "ta": "மூத்த குடிமக்கள் ஓய்வூதியம் மற்றும் சமூக பாதுகாப்பு வழிகாட்டல்.",
            "hi": "वरिष्ठ नागरिक पेंशन और सामाजिक सुरक्षा मार्गदर्शन।",
        },
        "icon": "HeartHandshake",
    },
    {
        "id": "healthcare",
        "label": {"en": "Public Healthcare", "ta": "பொது சுகாதாரம்", "hi": "सार्वजनिक स्वास्थ्य"},
        "description": {
            "en": "Public health insurance and scheme information.",
            "ta": "பொது மருத்துவ காப்பீடு மற்றும் திட்ட தகவல்கள்.",
            "hi": "सार्वजनिक स्वास्थ्य बीमा और योजना जानकारी।",
        },
        "icon": "Stethoscope",
    },
    {
        "id": "banking",
        "label": {"en": "Banking Guidance", "ta": "வங்கி வழிகாட்டல்", "hi": "बैंकिंग मार्गदर्शन"},
        "description": {
            "en": "Basic savings accounts and safe DBT readiness.",
            "ta": "அடிப்படை சேமிப்பு கணக்கு மற்றும் பாதுகாப்பான DBT வழிகாட்டல்.",
            "hi": "बुनियादी बचत खाता और सुरक्षित DBT तैयारी।",
        },
        "icon": "Landmark",
    },
]

SEED_SOURCES: list[dict[str, Any]] = [
    {
        "id": "src-tnesevai",
        "title": "Tamil Nadu e-Sevai Official Portal",
        "url": "https://www.tnesevai.tn.gov.in/",
        "authority": "Tamil Nadu e-Governance Agency (TNeGA)",
        "category": "certificates",
        "last_verified_date": "2026-12-01",
        "verification_status": "verified_reference",
        "notes": "Reference portal URL for Tamil Nadu revenue certificates. Check current fees & rules directly on the portal.",
    },
    {
        "id": "src-uidai",
        "title": "UIDAI myAadhaar Official Portal",
        "url": "https://myaadhaar.uidai.gov.in/",
        "authority": "Unique Identification Authority of India",
        "category": "identity",
        "last_verified_date": "2026-12-01",
        "verification_status": "verified_reference",
        "notes": "Official portal for Aadhaar address update guidance and document list.",
    },
    {
        "id": "src-nsp",
        "title": "National Scholarship Portal (NSP)",
        "url": "https://scholarships.gov.in/",
        "authority": "Ministry of Electronics & IT / GoI",
        "category": "education",
        "last_verified_date": "2026-12-01",
        "verification_status": "verified_reference",
        "notes": "Official central scholarship application portal.",
    },
    {
        "id": "src-tnvelaivaaippu",
        "title": "Tamil Nadu Employment Exchange Portal",
        "url": "https://tnvelaivaaippu.gov.in/",
        "authority": "Dept. of Employment and Training, Tamil Nadu",
        "category": "employment",
        "last_verified_date": "2026-12-01",
        "verification_status": "verified_reference",
        "notes": "Official portal for registration and renewal of employment records.",
    },
    {
        "id": "src-pmkisan",
        "title": "PM-KISAN Official Portal",
        "url": "https://pmkisan.gov.in/",
        "authority": "Ministry of Agriculture & Farmers Welfare, GoI",
        "category": "agriculture",
        "last_verified_date": "2026-12-01",
        "verification_status": "verified_reference",
        "notes": "Official portal for PM-KISAN scheme guidelines and e-KYC info.",
    },
    {
        "id": "src-cmchis",
        "title": "CMCHIS Tamil Nadu Health Insurance Portal",
        "url": "https://www.cmchistn.com/",
        "authority": "Government of Tamil Nadu Health Department",
        "category": "healthcare",
        "last_verified_date": "2026-12-01",
        "verification_status": "verified_reference",
        "notes": "Official portal for Chief Minister's Comprehensive Health Insurance Scheme.",
    },
    {
        "id": "src-rbi",
        "title": "Reserve Bank of India — Financial Inclusion & BSBDA",
        "url": "https://www.rbi.org.in/",
        "authority": "Reserve Bank of India",
        "category": "banking",
        "last_verified_date": "2026-12-01",
        "verification_status": "verified_reference",
        "notes": "General public banking guidance and basic savings bank deposit account information.",
    },
]

SEED_SERVICES: list[dict[str, Any]] = [
    {
        "id": "svc-income-certificate",
        "slug": "income_certificate",
        "category": "certificates",
        "title": {
            "en": "Income Certificate (Tamil Nadu)",
            "ta": "வருமான சான்றிதழ் (தமிழ்நாடு)",
            "hi": "आय प्रमाण पत्र (तमिलनाडु)",
        },
        "description": {
            "en": "Official document stating annual family income, commonly needed for scholarships, fee concessions, and welfare schemes. This guide helps you prepare details before visiting the official e-Sevai portal or centre.",
            "ta": "கல்வி உதவித்தொகை, கட்டண சலுகை மற்றும் நலத்திட்டங்களுக்கு தேவையான குடும்ப ஆண்டு வருமானத்தை குறிப்பிடும் சான்றிதழ். அதிகாரப்பூர்வ இ-சேவை மையம் அல்லது இணையதளத்தில் விண்ணப்பிக்கும் முன் தகவல்களை தயாரிக்க இந்த வழிகாட்டி உதவும்.",
            "hi": "छात्रवृत्ति, शुल्क छूट और कल्याणकारी योजनाओं के लिए आवश्यक वार्षिक पारिवारिक आय प्रमाण पत्र। आधिकारिक ई-सेवा पोर्टल पर आवेदन से पहले विवरण तैयार करने में यह गाइड मदद करता है।",
        },
        "who_can_apply": {
            "en": ["Permanent residents of Tamil Nadu", "Parents/guardians applying for a student", "Self-employed or salaried earners needing income proof"],
            "ta": ["தமிழ்நாட்டில் நிரந்தரமாக வசிப்பவர்கள்", "மாணவர்களுக்காக விண்ணப்பிக்கும் பெற்றோர்/பாதுகாவலர்", "வருமான ஆதாரம் தேவைப்படும் பணியாளர்கள்"],
            "hi": ["तमिलनाडु के स्थायी निवासी", "छात्र के लिए आवेदन करने वाले माता-पिता/अभिभावक", "आय प्रमाण की आवश्यकता वाले व्यक्ति"],
        },
        "eligibility_criteria": [
            {
                "id": "residency_tn",
                "type": "boolean",
                "expected": True,
                "label": {
                    "en": "Do you currently reside in Tamil Nadu?",
                    "ta": "நீங்கள் தற்போது தமிழ்நாட்டில் வசிக்கிறீர்களா?",
                    "hi": "क्या आप वर्तमान में तमिलनाडु में रहते हैं?",
                },
                "explanation": {
                    "en": "Tamil Nadu e-Sevai issues revenue income certificates for Tamil Nadu residents.",
                    "ta": "தமிழ்நாடு இ-சேவை தமிழ்நாட்டில் வசிப்பவர்களுக்கான வருமான சான்றிதழை வழங்குகிறது.",
                    "hi": "तमिलनाडु ई-सेवा राज्य के निवासियों के लिए आय प्रमाण पत्र जारी करता है।",
                },
            },
            {
                "id": "has_address_proof",
                "type": "boolean",
                "expected": True,
                "label": {
                    "en": "Do you have valid address proof (Ration card, Aadhaar, Voter ID, or utility bill)?",
                    "ta": "செல்லுபடியாகும் முகவரி ஆதாரம் (ரேஷன் கார்டு, ஆதார், வாக்காளர் அட்டை) உள்ளதா?",
                    "hi": "क्या आपके पास वैध पता प्रमाण (राशन कार्ड, आधार, वोटर आईडी) है?",
                },
                "explanation": {
                    "en": "Address proof is generally requested to verify your taluk/village jurisdiction.",
                    "ta": "உங்கள் தாலுகா/கிராமத்தை உறுதிப்படுத்த முகவரி ஆதாரம் தேவைப்படுகிறது.",
                    "hi": "आपके तालुक/ग्राम क्षेत्राधिकार की पुष्टि के लिए पता प्रमाण आवश्यक है।",
                },
            },
            {
                "id": "has_income_proof",
                "type": "boolean",
                "expected": True,
                "label": {
                    "en": "Do you have a salary slip, employer letter, or self-declaration of family income?",
                    "ta": "சம்பள சீட்டு, நிறுவன கடிதம் அல்லது சுய வருமான அறிவிப்பு உள்ளதா?",
                    "hi": "क्या आपके पास वेतन पर्ची, नियोक्ता पत्र या आय स्व-घोषणा है?",
                },
                "explanation": {
                    "en": "Supporting proof or a signed self-declaration helps the revenue officer review your application.",
                    "ta": "வருவாய் அதிகாரி சரிபார்க்க வருமான ஆதாரம் அல்லது சுய அறிவிப்பு உதவும்.",
                    "hi": "राजस्व अधिकारी की जांच के लिए आय प्रमाण या स्व-घोषणा सहायक होती है।",
                },
            },
        ],
        "required_documents": [
            {"id": "photo", "name": {"en": "Passport-size photograph", "ta": "பாஸ்போர்ட் அளவு புகைப்படம்", "hi": "पासपोर्ट आकार का फोटो"}, "required": True},
            {"id": "address_proof", "name": {"en": "Address Proof (Ration card / Voter ID / Aadhaar / Utility bill)", "ta": "முகவரி ஆதாரம் (ரேஷன் கார்டு / வாக்காளர் அட்டை / ஆதார்)", "hi": "पता प्रमाण (राशन कार्ड / वोटर आईडी / आधार)"}, "required": True},
            {"id": "income_proof", "name": {"en": "Salary slip / Income proof (if salaried) or Self-declaration", "ta": "சம்பள சீட்டு / வருமான ஆதாரம் அல்லது சுய அறிவிப்பு", "hi": "वेतन पर्ची / आय प्रमाण या स्व-घोषणा"}, "required": True},
            {"id": "smart_card", "name": {"en": "Family / Smart Ration Card (if available)", "ta": "குடும்ப / ஸ்மார்ட் ரேஷன் அட்டை (இருந்தால்)", "hi": "परिवार / स्मार्ट राशन कार्ड (यदि उपलब्ध हो)"}, "required": False},
        ],
        "application_steps": [
            {"step": 1, "title": {"en": "Prepare documents", "ta": "ஆவணங்களை தயாரிக்கவும்", "hi": "दस्तावेज़ तैयार करें"}, "detail": {"en": "Gather photo, address proof, and family income details. Never share OTPs with strangers.", "ta": "புகைப்படம், முகவரி ஆதாரம் மற்றும் குடும்ப வருமான விவரங்களை தயாரிக்கவும். OTP-யை யாரிடமும் பகிர வேண்டாம்.", "hi": "फोटो, पता प्रमाण और आय विवरण एकत्र करें। किसी को OTP न बताएं।"}},
            {"step": 2, "title": {"en": "Draft details in ACCESSMATE AI", "ta": "ACCESSMATE AI-ல் விவரங்களை தயாரிக்கவும்", "hi": "ACCESSMATE AI में विवरण तैयार करें"}, "detail": {"en": "Use our Smart Form Wizard to prepare and review a printable summary sheet (this does not submit to the government).", "ta": "அச்சிடக்கூடிய சுருக்க படிவத்தை தயாரிக்க எங்கள் ஸ்மார்ட் படிவ வழிகாட்டியை பயன்படுத்தவும் (இது அரசுக்கு நேரடியாக சமர்ப்பிக்காது).", "hi": "समीक्षा और प्रिंट करने योग्य सारांश तैयार करने के लिए हमारे स्मार्ट फॉर्म विज़ार्ड का उपयोग करें।"}},
            {"step": 3, "title": {"en": "Apply via official e-Sevai portal or centre", "ta": "அதிகாரப்பூர்வ இ-சேவை மையம் / இணையதளத்தில் விண்ணப்பிக்கவும்", "hi": "आधिकारिक ई-सेवा पोर्टल या केंद्र पर आवेदन करें"}, "detail": {"en": "Visit tnesevai.tn.gov.in or your nearest authorized e-Sevai centre to submit the official application.", "ta": "tnesevai.tn.gov.in அல்லது அருகிலுள்ள அங்கீகரிக்கப்பட்ட இ-சேவை மையத்திற்கு சென்று விண்ணப்பிக்கவும்.", "hi": "आधिकारिक आवेदन के लिए tnesevai.tn.gov.in या निकटतम अधिकृत ई-सेवा केंद्र पर जाएं।"}},
            {"step": 4, "title": {"en": "Save your official acknowledgement", "ta": "அதிகாரப்பூர்வ ரசீதை பாதுகாக்கவும்", "hi": "आधिकारिक पावती सुरक्षित रखें"}, "detail": {"en": "Keep the official receipt issued by e-Sevai to track your application on the government portal.", "ta": "அரசு இணையதளத்தில் நிலையை அறிய இ-சேவை வழங்கும் ரசீதை பாதுகாப்பாக வைத்திருங்கள்.", "hi": "आधिकारिक पोर्टल पर स्थिति जानने के लिए ई-सेवा की पावती संभाल कर रखें।"}},
        ],
        "fees_verified": "Verify current official e-Sevai fee on tnesevai.tn.gov.in before payment.",
        "processing_time_verified": "Varies by taluk verification; confirm on the official e-Sevai portal.",
        "official_website": "https://www.tnesevai.tn.gov.in/",
        "source_references": [
            {"title": "Tamil Nadu e-Sevai Official Portal", "url": "https://www.tnesevai.tn.gov.in/", "last_verified_date": "2026-12-01", "verification_status": "verified_reference"}
        ],
        "verification_status": "sample_demo",
        "last_verified_date": "2026-12-01",
        "is_popular": True,
    },
    {
        "id": "svc-community-certificate",
        "slug": "community_certificate",
        "category": "certificates",
        "title": {
            "en": "Community Certificate (Tamil Nadu)",
            "ta": "சாதி சான்றிதழ் (தமிழ்நாடு)",
            "hi": "जाति / समुदाय प्रमाण पत्र (तमिलनाडु)",
        },
        "description": {
            "en": "Guidance to prepare documents and details for a community certificate through the official Tamil Nadu e-Sevai system.",
            "ta": "தமிழ்நாடு இ-சேவை மூலம் சாதி சான்றிதழ் விண்ணப்பிப்பதற்கான ஆவணங்கள் மற்றும் விவரங்களை தயாரிக்கும் வழிகாட்டி.",
            "hi": "तमिलनाडु ई-सेवा के माध्यम से समुदाय प्रमाण पत्र के लिए दस्तावेज़ तैयार करने का मार्गदर्शन।",
        },
        "who_can_apply": {
            "en": ["Residents of Tamil Nadu eligible under notified community categories"],
            "ta": ["தமிழ்நாட்டில் அறிவிக்கப்பட்ட சமூக பிரிவுகளின் கீழ் தகுதியுள்ள குடியிருப்பாளர்கள்"],
            "hi": ["अधिसूचित समुदाय श्रेणियों के तहत तमिलनाडु के निवासी"],
        },
        "eligibility_criteria": [
            {"id": "residency_tn", "type": "boolean", "expected": True, "label": {"en": "Do you reside in Tamil Nadu?", "ta": "நீங்கள் தமிழ்நாட்டில் வசிக்கிறீர்களா?", "hi": "क्या आप तमिलनाडु में रहते हैं?"}, "explanation": {"en": "Issued by Tamil Nadu revenue authorities.", "ta": "தமிழ்நாடு வருவாய் அதிகாரிகளால் வழங்கப்படுகிறது.", "hi": "तमिलनाडु राजस्व अधिकारियों द्वारा जारी।"}},
            {"id": "family_cert_available", "type": "boolean", "expected": True, "label": {"en": "Do you have a parent or sibling's community certificate?", "ta": "பெற்றோர் அல்லது உடன்பிறந்தவரின் சாதி சான்றிதழ் உள்ளதா?", "hi": "क्या आपके पास माता-पिता या भाई-बहन का प्रमाण पत्र है?"}, "explanation": {"en": "Usually requested as supporting verification during field enquiry.", "ta": "கள விசாரணையின்போது ஆதாரமாக கேட்கப்படலாம்.", "hi": "सत्यापन के दौरान सहायक प्रमाण के रूप में उपयोगी।"}},
        ],
        "required_documents": [
            {"id": "photo", "name": {"en": "Passport-size photograph", "ta": "பாஸ்போர்ட் அளவு புகைப்படம்", "hi": "पासपोर्ट आकार फोटो"}, "required": True},
            {"id": "address_proof", "name": {"en": "Address Proof", "ta": "முகவரி ஆதாரம்", "hi": "पता प्रमाण"}, "required": True},
            {"id": "parent_community_cert", "name": {"en": "Parent/Sibling Community Certificate (if available)", "ta": "பெற்றோர்/உடன்பிறந்தவர் சாதி சான்றிதழ்", "hi": "माता-पिता/भाई-बहन का समुदाय प्रमाण पत्र"}, "required": False},
        ],
        "application_steps": [
            {"step": 1, "title": {"en": "Collect supporting proofs", "ta": "ஆதாரங்களை சேகரிக்கவும்", "hi": "प्रमाण एकत्र करें"}, "detail": {"en": "Keep address proof and family community certificate ready.", "ta": "முகவரி ஆதாரம் மற்றும் குடும்ப சாதி சான்றிதழை தயாராக வைக்கவும்.", "hi": "पता प्रमाण और पारिवारिक प्रमाण पत्र तैयार रखें।"}},
            {"step": 2, "title": {"en": "Submit at e-Sevai", "ta": "இ-சேவையில் சமர்ப்பிக்கவும்", "hi": "ई-सेवा में जमा करें"}, "detail": {"en": "Apply only through tnesevai.tn.gov.in or an authorized e-Sevai centre.", "ta": "tnesevai.tn.gov.in அல்லது அங்கீகரிக்கப்பட்ட இ-சேவை மையத்தின் மூலம் மட்டும் விண்ணப்பிக்கவும்.", "hi": "केवल tnesevai.tn.gov.in या अधिकृत ई-सेवा केंद्र से आवेदन करें।"}},
        ],
        "fees_verified": "Verify current official fee on tnesevai.tn.gov.in.",
        "processing_time_verified": "Varies by verification level; confirm on official portal.",
        "official_website": "https://www.tnesevai.tn.gov.in/",
        "source_references": [
            {"title": "Tamil Nadu e-Sevai Official Portal", "url": "https://www.tnesevai.tn.gov.in/", "last_verified_date": "2026-12-01", "verification_status": "verified_reference"}
        ],
        "verification_status": "sample_demo",
        "last_verified_date": "2026-12-01",
        "is_popular": True,
    },
    {
        "id": "svc-aadhaar-address",
        "slug": "aadhaar_address_update",
        "category": "identity",
        "title": {
            "en": "Aadhaar Address Update Guidance",
            "ta": "ஆதார் முகவரி புதுப்பிப்பு வழிகாட்டி",
            "hi": "आधार पता अपडेट मार्गदर्शन",
        },
        "description": {
            "en": "Step-by-step preparation guide for updating your residential address on the official UIDAI myAadhaar portal or Aadhaar Seva Kendra.",
            "ta": "அதிகாரப்பூர்வ UIDAI myAadhaar இணையதளம் அல்லது ஆதார் சேவை மையத்தில் உங்கள் முகவரியை புதுப்பிக்க எளிய வழிகாட்டி.",
            "hi": "आधिकारिक UIDAI myAadhaar पोर्टल या आधार सेवा केंद्र पर अपना पता अपडेट करने का मार्गदर्शन।",
        },
        "who_can_apply": {
            "en": ["Aadhaar holders who have moved to a new address"],
            "ta": ["புதிய முகவரிக்கு மாறிய ஆதார் வைத்திருப்பவர்கள்"],
            "hi": ["नए पते पर जाने वाले आधार धारक"],
        },
        "eligibility_criteria": [
            {"id": "has_aadhaar", "type": "boolean", "expected": True, "label": {"en": "Do you have an Aadhaar number?", "ta": "உங்களிடம் ஆதார் எண் உள்ளதா?", "hi": "क्या आपके पास आधार नंबर है?"}, "explanation": {"en": "Address update requires an existing Aadhaar record.", "ta": "முகவரி புதுப்பிக்க ஆதார் எண் அவசியம்.", "hi": "पता अपडेट के लिए मौजूदा आधार आवश्यक है।"}},
            {"id": "mobile_linked", "type": "boolean", "expected": True, "label": {"en": "Is your mobile number linked to Aadhaar for online OTP login?", "ta": "ஆன்லைன் OTP-க்கு உங்கள் கைபேசி எண் ஆதாருடன் இணைக்கப்பட்டுள்ளதா?", "hi": "क्या आपका मोबाइल नंबर आधार से लिंक है?"}, "explanation": {"en": "Online updates require OTP on the linked mobile. Otherwise visit an Aadhaar Seva Kendra.", "ta": "ஆன்லைன் புதுப்பிப்பிற்கு OTP அவசியம். இல்லையெனில் ஆதார் சேவை மையத்திற்கு செல்லவும்.", "hi": "ऑनलाइन अपडेट के लिए OTP आवश्यक है। अन्यथा आधार सेवा केंद्र पर जाएं।"}},
        ],
        "required_documents": [
            {"id": "poa", "name": {"en": "Valid Proof of Address accepted by UIDAI (e.g., Passport, Voter ID, Bank Statement, Electricity Bill)", "ta": "UIDAI ஏற்கும் முகவரி ஆதாரம் (பாஸ்போர்ட், வாக்காளர் அட்டை, மின் கட்டண ரசீது)", "hi": "UIDAI द्वारा स्वीकृत पता प्रमाण (पासपोर्ट, वोटर आईडी, बिजली बिल)"}, "required": True},
        ],
        "application_steps": [
            {"step": 1, "title": {"en": "Check accepted documents", "ta": "ஏற்கப்படும் ஆவணங்களை சரிபார்க்கவும்", "hi": "स्वीकृत दस्तावेज़ जांचें"}, "detail": {"en": "Verify the latest UIDAI list of supporting documents at myaadhaar.uidai.gov.in.", "ta": "myaadhaar.uidai.gov.in-ல் சமீபத்திய ஆவண பட்டியலை சரிபார்க்கவும்.", "hi": "myaadhaar.uidai.gov.in पर नवीनतम दस्तावेज़ सूची देखें।"}},
            {"step": 2, "title": {"en": "Update via official portal or centre", "ta": "அதிகாரப்பூர்வ இணையதளம் / மையத்தில் புதுப்பிக்கவும்", "hi": "आधिकारिक पोर्टल / केंद्र पर अपडेट करें"}, "detail": {"en": "Never share your Aadhaar OTP with anyone. Log in directly at myaadhaar.uidai.gov.in.", "ta": "உங்கள் ஆதார் OTP-யை யாரிடமும் பகிர வேண்டாம். நேரடியாக myaadhaar.uidai.gov.in-ல் உள்நுழையவும்.", "hi": "अपना OTP किसी के साथ साझा न करें। सीधे myaadhaar.uidai.gov.in पर लॉग इन करें।"}},
        ],
        "fees_verified": "Verify current UIDAI update fee on myaadhaar.uidai.gov.in.",
        "processing_time_verified": "Confirm current processing timelines on UIDAI portal.",
        "official_website": "https://myaadhaar.uidai.gov.in/",
        "source_references": [
            {"title": "UIDAI myAadhaar Official Portal", "url": "https://myaadhaar.uidai.gov.in/", "last_verified_date": "2026-12-01", "verification_status": "verified_reference"}
        ],
        "verification_status": "sample_demo",
        "last_verified_date": "2026-12-01",
        "is_popular": True,
    },
    {
        "id": "svc-scholarship",
        "slug": "post_matric_scholarship",
        "category": "education",
        "title": {
            "en": "Post-Matric Scholarship Guidance (NSP)",
            "ta": "மெட்ரிக்-பிந்தைய கல்வி உதவித்தொகை (NSP)",
            "hi": "पोस्ट-मैट्रिक छात्रवृत्ति मार्गदर्शन (NSP)",
        },
        "description": {
            "en": "Preparation guide for students applying to central and state post-matric scholarships via the National Scholarship Portal.",
            "ta": "தேசிய உதவித்தொகை இணையதளம் (NSP) மூலம் கல்வி உதவித்தொகை விண்ணப்பிக்கும் மாணவர்களுக்கான தயாரிப்பு வழிகாட்டி.",
            "hi": "राष्ट्रीय छात्रवृत्ति पोर्टल (NSP) के माध्यम से छात्रवृत्ति आवेदन के लिए तैयारी गाइड।",
        },
        "who_can_apply": {
            "en": ["Students enrolled in recognized post-matric institutions (Class 11 to PhD)", "Students meeting specific scheme income and category criteria"],
            "ta": ["அங்கீகரிக்கப்பட்ட கல்வி நிறுவனங்களில் படிக்கும் மாணவர்கள்", "திட்ட வருமான மற்றும் சமூக வரம்புகளுக்குள் உள்ள மாணவர்கள்"],
            "hi": ["मान्यता प्राप्त संस्थानों में नामांकित छात्र", "योजना की आय और श्रेणी मानदंड पूरा करने वाले छात्र"],
        },
        "eligibility_criteria": [
            {"id": "enrolled", "type": "boolean", "expected": True, "label": {"en": "Are you enrolled in a recognized school/college/university?", "ta": "நீங்கள் அங்கீகரிக்கப்பட்ட பள்ளி/கல்லூரியில் படிக்கிறீர்களா?", "hi": "क्या आप किसी मान्यता प्राप्त संस्थान में नामांकित हैं?"}, "explanation": {"en": "Institution verification is required for NSP scholarships.", "ta": "NSP உதவித்தொகைக்கு கல்வி நிறுவன சரிபார்ப்பு அவசியம்.", "hi": "NSP छात्रवृत्ति के लिए संस्थान सत्यापन आवश्यक है।"}},
            {"id": "has_bank_account", "type": "boolean", "expected": True, "label": {"en": "Do you have a personal/eligible bank account for Direct Benefit Transfer?", "ta": "உங்களிடம் வங்கி கணக்கு உள்ளதா?", "hi": "क्या आपके पास बैंक खाता है?"}, "explanation": {"en": "Scholarships are disbursed via DBT directly to an active bank account.", "ta": "உதவித்தொகை நேரடியாக வங்கி கணக்கில் செலுத்தப்படும்.", "hi": "छात्रवृत्ति सीधे बैंक खाते में भेजी जाती है।"}},
            {"id": "has_income_cert", "type": "boolean", "expected": True, "label": {"en": "Do you have a current family income certificate?", "ta": "நடப்பு குடும்ப வருமான சான்றிதழ் உள்ளதா?", "hi": "क्या आपके पास आय प्रमाण पत्र है?"}, "explanation": {"en": "Most post-matric schemes require a valid income certificate.", "ta": "பெரும்பாலான உதவித்தொகை திட்டங்களுக்கு வருமான சான்றிதழ் தேவை.", "hi": "अधिकांश योजनाओं में आय प्रमाण पत्र आवश्यक है।"}},
        ],
        "required_documents": [
            {"id": "bonafide", "name": {"en": "Institute Bonafide / Enrollment Proof", "ta": "கல்வி நிறுவன படிப்பு சான்று", "hi": "संस्थान नामांकन प्रमाण"}, "required": True},
            {"id": "income_cert", "name": {"en": "Valid Income Certificate", "ta": "வருமான சான்றிதழ்", "hi": "आय प्रमाण पत्र"}, "required": True},
            {"id": "marksheet", "name": {"en": "Previous Examination Marksheet", "ta": "முந்தைய தேர்வு மதிப்பெண் பட்டியல்", "hi": "पिछली परीक्षा की अंकतालिका"}, "required": True},
            {"id": "passbook", "name": {"en": "Bank Passbook Front Page", "ta": "வங்கி பாஸ்புக் முதல் பக்கம்", "hi": "बैंक पासबुक का प्रथम पृष्ठ"}, "required": True},
        ],
        "application_steps": [
            {"step": 1, "title": {"en": "Check scheme deadlines on NSP", "ta": "NSP இணையதளத்தில் கடைசி தேதியை சரிபார்க்கவும்", "hi": "NSP पर अंतिम तिथि जांचें"}, "detail": {"en": "Deadlines and income limits change every academic year. Verify at scholarships.gov.in.", "ta": "ஒவ்வொரு ஆண்டும் கடைசி தேதி மாறுபடும். scholarships.gov.in-ல் சரிபார்க்கவும்.", "hi": "अंतिम तिथि हर वर्ष बदलती है। scholarships.gov.in पर सत्यापित करें।"}},
            {"step": 2, "title": {"en": "Prepare form & review documents", "ta": "படிவம் மற்றும் ஆவணங்களை தயாரிக்கவும்", "hi": "फॉर्म और दस्तावेज़ तैयार करें"}, "detail": {"en": "Make sure name spellings match across marksheet, Aadhaar, and bank passbook.", "ta": "பெயர் எழுத்துப்பிழை இல்லாமல் அனைத்து ஆவணங்களிலும் ஒரே மாதிரி உள்ளதா என சரிபார்க்கவும்.", "hi": "सुनिश्चित करें कि सभी दस्तावेज़ों में नाम की वर्तनी एक समान हो।"}},
        ],
        "fees_verified": "Official NSP applications are generally free; verify on scholarships.gov.in.",
        "processing_time_verified": "Depends on institute, district, and state verification cycles.",
        "official_website": "https://scholarships.gov.in/",
        "source_references": [
            {"title": "National Scholarship Portal (NSP)", "url": "https://scholarships.gov.in/", "last_verified_date": "2026-12-01", "verification_status": "verified_reference"}
        ],
        "verification_status": "sample_demo",
        "last_verified_date": "2026-12-01",
        "is_popular": True,
    },
    {
        "id": "svc-employment-exchange",
        "slug": "employment_exchange",
        "category": "employment",
        "title": {
            "en": "Employment Exchange Registration (TN)",
            "ta": "வேலைவாய்ப்பு அலுவலக பதிவு (தமிழ்நாடு)",
            "hi": "रोजगार कार्यालय पंजीकरण (तमिलनाडु)",
        },
        "description": {
            "en": "Guide to registering or renewing your educational qualifications on Tamil Nadu's public employment portal.",
            "ta": "தமிழ்நாடு வேலைவாய்ப்பு இணையதளத்தில் கல்வித் தகுதியை பதிவு செய்ய அல்லது புதுப்பிக்க வழிகாட்டி.",
            "hi": "तमिलनाडु रोजगार पोर्टल पर अपनी शैक्षिक योग्यता पंजीकृत या नवीनीकृत करने का मार्गदर्शन।",
        },
        "who_can_apply": {
            "en": ["Job seekers residing in Tamil Nadu with school, diploma, or degree qualifications"],
            "ta": ["பள்ளி, டிப்ளமோ அல்லது பட்டப்படிப்பு முடித்த தமிழ்நாடு வேலைதேடுபவர்கள்"],
            "hi": ["तमिलनाडु के नौकरी चाहने वाले नागरिक"],
        },
        "eligibility_criteria": [
            {"id": "residency_tn", "type": "boolean", "expected": True, "label": {"en": "Are you a resident of Tamil Nadu?", "ta": "நீங்கள் தமிழ்நாட்டில் வசிக்கிறீர்களா?", "hi": "क्या आप तमिलनाडु के निवासी हैं?"}, "explanation": {"en": "State employment exchange covers Tamil Nadu residents.", "ta": "மாநில வேலைவாய்ப்பு பதிவு தமிழ்நாட்டில் வசிப்பவர்களுக்கானது.", "hi": "राज्य रोजगार कार्यालय तमिलनाडु निवासियों के लिए है।"}},
        ],
        "required_documents": [
            {"id": "edu_certs", "name": {"en": "Educational Qualification Certificates & Marksheets", "ta": "கல்வித் தகுதி சான்றிதழ்கள்", "hi": "शैक्षिक योग्यता प्रमाण पत्र"}, "required": True},
            {"id": "address_proof", "name": {"en": "Address Proof / Ration Card", "ta": "முகவரி ஆதாரம்", "hi": "पता प्रमाण"}, "required": True},
        ],
        "application_steps": [
            {"step": 1, "title": {"en": "Gather marksheet dates & registration numbers", "ta": "மதிப்பெண் பட்டியல் எண்களை சேகரிக்கவும்", "hi": "अंकतालिका संख्या एकत्र करें"}, "detail": {"en": "Keep year of passing, board/university name, and marks ready.", "ta": "தேர்ச்சி ஆண்டு, பல்கலைக்கழக பெயர், மதிப்பெண்களை தயாராக வைக்கவும்.", "hi": "उत्तीर्ण होने का वर्ष और बोर्ड/विश्वविद्यालय का नाम तैयार रखें।"}},
            {"step": 2, "title": {"en": "Register on official portal", "ta": "அதிகாரப்பூர்வ இணையதளத்தில் பதிவு செய்யவும்", "hi": "आधिकारिक पोर्टल पर पंजीकरण करें"}, "detail": {"en": "Submit directly at tnvelaivaaippu.gov.in and note your renewal date.", "ta": "tnvelaivaaippu.gov.in-ல் பதிவு செய்து புதுப்பித்தல் தேதியை குறிக்கவும்.", "hi": "tnvelaivaaippu.gov.in पर पंजीकरण करें और नवीनीकरण तिथि नोट करें।"}},
        ],
        "fees_verified": "Verify on tnvelaivaaippu.gov.in.",
        "processing_time_verified": "Confirm on official portal.",
        "official_website": "https://tnvelaivaaippu.gov.in/",
        "source_references": [
            {"title": "Tamil Nadu Employment Exchange Portal", "url": "https://tnvelaivaaippu.gov.in/", "last_verified_date": "2026-12-01", "verification_status": "verified_reference"}
        ],
        "verification_status": "sample_demo",
        "last_verified_date": "2026-12-01",
        "is_popular": False,
    },
    {
        "id": "svc-pm-kisan",
        "slug": "pm_kisan",
        "category": "agriculture",
        "title": {
            "en": "PM-KISAN Farmer Support Guidance",
            "ta": "பிஎம்-கிசான் விவசாயி ஆதரவு வழிகாட்டி",
            "hi": "पीएम-किसान सहायता मार्गदर्शन",
        },
        "description": {
            "en": "Understand documentation and e-KYC preparation needed for landholding farmer families under PM-KISAN.",
            "ta": "பிஎம்-கிசான் திட்டத்திற்கு தேவையான நில ஆவணங்கள் மற்றும் e-KYC தயாரிப்பை எளிமையாக அறிந்து கொள்ளுங்கள்.",
            "hi": "पीएम-किसान के तहत भूमिधारक किसान परिवारों के लिए आवश्यक दस्तावेज़ और ई-केवाईसी तैयारी।",
        },
        "who_can_apply": {
            "en": ["Eligible landholding farmer families as defined under official scheme exclusion rules"],
            "ta": ["அதிகாரப்பூர்வ திட்ட விதிகளின் கீழ் தகுதியுள்ள நிலம் வைத்திருக்கும் விவசாய குடும்பங்கள்"],
            "hi": ["आधिकारिक योजना नियमों के अनुसार पात्र भूमिधारक किसान परिवार"],
        },
        "eligibility_criteria": [
            {"id": "owns_land", "type": "boolean", "expected": True, "label": {"en": "Does your family hold cultivable agricultural land in official land records?", "ta": "உங்கள் குடும்பத்தின் பெயரில் விவசாய நில ஆவணம் உள்ளதா?", "hi": "क्या आपके परिवार के नाम कृषि योग्य भूमि अभिलेख है?"}, "explanation": {"en": "Verified land record ownership is a core requirement.", "ta": "சரிபார்க்கப்பட்ட நில ஆவணம் முக்கிய தகுதியாகும்.", "hi": "सत्यापित भूमि अभिलेख मुख्य आवश्यक शर्त है।"}},
            {"id": "has_bank_account", "type": "boolean", "expected": True, "label": {"en": "Is there an Aadhaar-seeded active bank account?", "ta": "ஆதாருடன் இணைக்கப்பட்ட வங்கி கணக்கு உள்ளதா?", "hi": "क्या आधार से लिंक सक्रिय बैंक खाता है?"}, "explanation": {"en": "Required for direct benefit transfer.", "ta": "நேரடி பணப் பரிமாற்றத்திற்கு தேவை.", "hi": "प्रत्यक्ष लाभ अंतरण के लिए आवश्यक।"}},
        ],
        "required_documents": [
            {"id": "land_record", "name": {"en": "Cultivable Land Record (Patta / Chitta / Record of Rights)", "ta": "நில ஆவணம் (பட்டா / சிட்டா)", "hi": "भूमि अभिलेख (पट्टा / खसरा)"}, "required": True},
            {"id": "aadhaar", "name": {"en": "Aadhaar Card (for e-KYC)", "ta": "ஆதார் அட்டை (e-KYC-க்கு)", "hi": "आधार कार्ड (ई-केवाईसी हेतु)"}, "required": True},
            {"id": "bank_info", "name": {"en": "Active Bank Account Details", "ta": "வங்கி கணக்கு விவரங்கள்", "hi": "बैंक खाता विवरण"}, "required": True},
        ],
        "application_steps": [
            {"step": 1, "title": {"en": "Verify official exclusion rules", "ta": "அதிகாரப்பூர்வ விலக்கு விதிகளை சரிபார்க்கவும்", "hi": "आधिकारिक अपवर्जन नियम जांचें"}, "detail": {"en": "Check official PM-KISAN guidelines at pmkisan.gov.in.", "ta": "pmkisan.gov.in-ல் அதிகாரப்பூர்வ விதிகளை படிக்கவும்.", "hi": "pmkisan.gov.in पर आधिकारिक दिशानिर्देश देखें।"}},
            {"step": 2, "title": {"en": "Complete e-KYC on official portal or CSC", "ta": "அதிகாரப்பூர்வ இணையதளம் / CSC-ல் e-KYC செய்யவும்", "hi": "पोर्टल या CSC पर ई-केवाईसी करें"}, "detail": {"en": "Only use official portals or authorized Common Service Centres.", "ta": "அதிகாரப்பூர்வ இணையதளம் அல்லது அங்கீகரிக்கப்பட்ட CSC மையங்களை மட்டும் பயன்படுத்தவும்.", "hi": "केवल आधिकारिक पोर्टल या अधिकृत CSC केंद्रों का उपयोग करें।"}},
        ],
        "fees_verified": "Verify on pmkisan.gov.in.",
        "processing_time_verified": "Subject to state/district verification cycles.",
        "official_website": "https://pmkisan.gov.in/",
        "source_references": [
            {"title": "PM-KISAN Official Portal", "url": "https://pmkisan.gov.in/", "last_verified_date": "2026-12-01", "verification_status": "verified_reference"}
        ],
        "verification_status": "sample_demo",
        "last_verified_date": "2026-12-01",
        "is_popular": False,
    },
    {
        "id": "svc-senior-pension",
        "slug": "senior_citizen_pension",
        "category": "welfare",
        "title": {
            "en": "Old Age Pension (OAP) Guidance (TN)",
            "ta": "முதியோர் ஓய்வூதிய திட்ட வழிகாட்டி (தமிழ்நாடு)",
            "hi": "वृद्धावस्था पेंशन मार्गदर्शन (तमिलनाडु)",
        },
        "description": {
            "en": "Simple preparation guide for senior citizens exploring Tamil Nadu's Old Age Pension scheme via e-Sevai or local revenue office.",
            "ta": "இ-சேவை அல்லது வருவாய் அலுவலகம் மூலம் முதியோர் ஓய்வூதிய திட்டத்திற்கு தயாராவதற்கான எளிய வழிகாட்டி.",
            "hi": "ई-सेवा या राजस्व कार्यालय के माध्यम से वृद्धावस्था पेंशन की तैयारी के लिए सरल मार्गदर्शन।",
        },
        "who_can_apply": {
            "en": ["Senior citizens meeting age and destitute/financial criteria set by Tamil Nadu Social Welfare / Revenue Dept."],
            "ta": ["வயது மற்றும் பொருளாதார தகுதிகளை பூர்த்தி செய்யும் மூத்த குடிமக்கள்"],
            "hi": ["आयु और आर्थिक मानदंड पूरा करने वाले वरिष्ठ नागरिक"],
        },
        "eligibility_criteria": [
            {"id": "age_60_plus", "type": "min_number", "expected": 60, "label": {"en": "What is the applicant's age (in years)?", "ta": "விண்ணப்பதாரரின் வயது என்ன?", "hi": "आवेदक की आयु (वर्षों में) क्या है?"}, "explanation": {"en": "Old age pension generally requires age 60 or above (verify exact category rule officially).", "ta": "முதியோர் ஓய்வூதியத்திற்கு பொதுவாக 60 வயது அல்லது அதற்கு மேல் இருக்க வேண்டும்.", "hi": "सामान्यतः 60 वर्ष या उससे अधिक आयु आवश्यक है।"}},
            {"id": "residency_tn", "type": "boolean", "expected": True, "label": {"en": "Does the applicant reside in Tamil Nadu?", "ta": "விண்ணப்பதாரர் தமிழ்நாட்டில் வசிக்கிறாரா?", "hi": "क्या आवेदक तमिलनाडु में रहते हैं?"}, "explanation": {"en": "Issued through local Tamil Nadu revenue jurisdiction.", "ta": "தமிழ்நாடு வருவாய் அதிகாரத்தின் மூலம் வழங்கப்படுகிறது.", "hi": "तमिलनाडु राजस्व क्षेत्राधिकार द्वारा प्रदान किया जाता है।"}},
        ],
        "required_documents": [
            {"id": "age_proof", "name": {"en": "Age Proof (Aadhaar / Voter ID / Birth Certificate)", "ta": "வயது ஆதாரம் (ஆதார் / வாக்காளர் அட்டை)", "hi": "आयु प्रमाण (आधार / वोटर आईडी)"}, "required": True},
            {"id": "address_proof", "name": {"en": "Address Proof / Ration Card", "ta": "முகவரி ஆதாரம் / ரேஷன் அட்டை", "hi": "पता प्रमाण / राशन कार्ड"}, "required": True},
            {"id": "bank_passbook", "name": {"en": "Bank / Post Office Passbook", "ta": "வங்கி / அஞ்சலக பாஸ்புக்", "hi": "बैंक / डाकघर पासबुक"}, "required": True},
            {"id": "photo", "name": {"en": "Passport-size Photograph", "ta": "பாஸ்போர்ட் அளவு புகைப்படம்", "hi": "पासपोर्ट आकार फोटो"}, "required": True},
        ],
        "application_steps": [
            {"step": 1, "title": {"en": "Prepare age & bank documents", "ta": "வயது மற்றும் வங்கி ஆவணங்களை தயாரிக்கவும்", "hi": "आयु और बैंक दस्तावेज़ तैयार करें"}, "detail": {"en": "Bring a family member or request our Human Assistance team if you need help reading forms.", "ta": "படிவங்களை படிக்க உதவி தேவைப்பட்டால் எங்கள் மனித உதவி குழுவை தொடர்பு கொள்ளவும்.", "hi": "फॉर्म पढ़ने में सहायता के लिए आप हमारे मानव सहायता अनुभाग का उपयोग कर सकते हैं।"}},
            {"step": 2, "title": {"en": "Submit via e-Sevai / Taluk Office", "ta": "இ-சேவை / தாலுகா அலுவலகத்தில் விண்ணப்பிக்கவும்", "hi": "ई-सेवा / तहसील कार्यालय में जमा करें"}, "detail": {"en": "Always verify exact current pension criteria at tnesevai.tn.gov.in.", "ta": "தற்போதைய விதிகளை tnesevai.tn.gov.in-ல் உறுதிப்படுத்தவும்.", "hi": "tnesevai.tn.gov.in पर वर्तमान नियम अवश्य सत्यापित करें।"}},
        ],
        "fees_verified": "Verify current official fee on tnesevai.tn.gov.in.",
        "processing_time_verified": "Subject to field verification by Revenue Department.",
        "official_website": "https://www.tnesevai.tn.gov.in/",
        "source_references": [
            {"title": "Tamil Nadu e-Sevai Official Portal", "url": "https://www.tnesevai.tn.gov.in/", "last_verified_date": "2026-12-01", "verification_status": "verified_reference"}
        ],
        "verification_status": "sample_demo",
        "last_verified_date": "2026-12-01",
        "is_popular": True,
    },
    {
        "id": "svc-cmchis",
        "slug": "public_health_insurance",
        "category": "healthcare",
        "title": {
            "en": "CMCHIS Health Insurance Guidance",
            "ta": "முதலமைச்சரின் விரிவான மருத்துவக் காப்பீட்டுத் திட்டம்",
            "hi": "सीएमसीएचआईएस स्वास्थ्य बीमा मार्गदर्शन",
        },
        "description": {
            "en": "Overview of required documents and official portal references for Tamil Nadu's public health insurance scheme.",
            "ta": "தமிழ்நாட்டின் பொது மருத்துவக் காப்பீட்டுத் திட்டத்திற்கு தேவையான ஆவணங்கள் மற்றும் அதிகாரப்பூர்வ இணையதள தகவல்கள்.",
            "hi": "तमिलनाडु की सार्वजनिक स्वास्थ्य बीमा योजना के लिए आवश्यक दस्तावेज़ और आधिकारिक पोर्टल जानकारी।",
        },
        "who_can_apply": {
            "en": ["Families in Tamil Nadu meeting the scheme's notified income guidelines"],
            "ta": ["திட்ட வருமான வரம்பிற்குள் உள்ள தமிழ்நாடு குடும்பங்கள்"],
            "hi": ["योजना के आय दिशानिर्देशों को पूरा करने वाले तमिलनाडु परिवार"],
        },
        "eligibility_criteria": [
            {"id": "residency_tn", "type": "boolean", "expected": True, "label": {"en": "Is your family residing in Tamil Nadu?", "ta": "உங்கள் குடும்பம் தமிழ்நாட்டில் வசிக்கிறதா?", "hi": "क्या आपका परिवार तमिलनाडु में रहता है?"}, "explanation": {"en": "CMCHIS applies to eligible residents of Tamil Nadu.", "ta": "CMCHIS தமிழ்நாட்டில் வசிக்கும் தகுதியுள்ள குடும்பங்களுக்கானது.", "hi": "CMCHIS तमिलनाडु के पात्र निवासियों के लिए है।"}},
        ],
        "required_documents": [
            {"id": "income_cert", "name": {"en": "Income Certificate", "ta": "வருமான சான்றிதழ்", "hi": "आय प्रमाण पत्र"}, "required": True},
            {"id": "ration_card", "name": {"en": "Family Ration Card", "ta": "குடும்ப ரேஷன் அட்டை", "hi": "परिवार राशन कार्ड"}, "required": True},
            {"id": "aadhaar", "name": {"en": "Aadhaar Cards of Family Members", "ta": "குடும்ப உறுப்பினர்களின் ஆதார் அட்டைகள்", "hi": "परिवार के सदस्यों के आधार कार्ड"}, "required": True},
        ],
        "application_steps": [
            {"step": 1, "title": {"en": "Verify official income threshold", "ta": "வருமான வரம்பை சரிபார்க்கவும்", "hi": "आधिकारिक आय सीमा जांचें"}, "detail": {"en": "Check latest eligibility thresholds and empanelled hospitals at cmchistn.com.", "ta": "சமீபத்திய வரம்புகளையும் மருத்துவமனைகளையும் cmchistn.com-ல் பார்க்கவும்.", "hi": "cmchistn.com पर नवीनतम मानदंड और अस्पताल देखें।"}},
        ],
        "fees_verified": "Verify enrollment procedures directly on cmchistn.com.",
        "processing_time_verified": "Confirm at District Collectorate / CMCHIS kiosk.",
        "official_website": "https://www.cmchistn.com/",
        "source_references": [
            {"title": "CMCHIS Tamil Nadu Health Insurance Portal", "url": "https://www.cmchistn.com/", "last_verified_date": "2026-12-01", "verification_status": "verified_reference"}
        ],
        "verification_status": "sample_demo",
        "last_verified_date": "2026-12-01",
        "is_popular": False,
    },
    {
        "id": "svc-basic-banking",
        "slug": "basic_savings_account",
        "category": "banking",
        "title": {
            "en": "Basic Savings Bank Account & DBT Guide",
            "ta": "அடிப்படை சேமிப்பு கணக்கு & DBT வழிகாட்டி",
            "hi": "बुनियादी बचत बैंक खाता और DBT गाइड",
        },
        "description": {
            "en": "Plain-language guide on opening a Basic Savings Bank Deposit Account (BSBDA) and safely linking it for welfare Direct Benefit Transfers.",
            "ta": "அடிப்படை சேமிப்பு வங்கி கணக்கு (BSBDA) தொடங்குவது மற்றும் நலத்திட்ட உதவிகளுக்கு பாதுகாப்பாக இணைப்பது பற்றிய எளிய வழிகாட்டி.",
            "hi": "बुनियादी बचत बैंक जमा खाता (BSBDA) खोलने और इसे सुरक्षित रूप से DBT से जोड़ने की सरल गाइड।",
        },
        "who_can_apply": {
            "en": ["Any eligible resident without a regular savings account seeking zero-balance basic banking"],
            "ta": ["அடிப்படை சேமிப்பு கணக்கு தொடங்க விரும்பும் குடிமக்கள்"],
            "hi": ["बुनियादी बचत खाता खोलने के इच्छुक नागरिक"],
        },
        "eligibility_criteria": [
            {"id": "has_kyc", "type": "boolean", "expected": True, "label": {"en": "Do you have valid KYC identity/address proof?", "ta": "செல்லுபடியாகும் KYC அடையாள/முகவரி ஆதாரம் உள்ளதா?", "hi": "क्या आपके पास वैध KYC पहचान/पता प्रमाण है?"}, "explanation": {"en": "Banks require KYC documents as per RBI guidelines.", "ta": "RBI வழிகாட்டுதல்களின்படி வங்கிகளுக்கு KYC ஆவணங்கள் தேவை.", "hi": "RBI दिशानिर्देशों के अनुसार KYC दस्तावेज़ आवश्यक हैं।"}},
        ],
        "required_documents": [
            {"id": "kyc_id", "name": {"en": "Officially Valid Document (Aadhaar / Voter ID / Passport / Driving Licence)", "ta": "அடையாள ஆதாரம் (ஆதார் / வாக்காளர் அட்டை / பாஸ்போர்ட்)", "hi": "पहचान प्रमाण (आधार / वोटर आईडी / पासपोर्ट)"}, "required": True},
            {"id": "photo", "name": {"en": "Recent Passport Photographs", "ta": "சமீபத்திய பாஸ்போர்ட் புகைப்படங்கள்", "hi": "नवीनतम पासपोर्ट फोटो"}, "required": True},
        ],
        "application_steps": [
            {"step": 1, "title": {"en": "Visit a bank branch directly", "ta": "வங்கி கிளைக்கு நேரடியாக செல்லவும்", "hi": "सीधे बैंक शाखा पर जाएं"}, "detail": {"en": "Never share ATM PIN, CVV, passwords, or OTPs over phone or chat.", "ta": "ATM PIN, CVV, கடவுச்சொல் அல்லது OTP-யை ஒருபோதும் யாரிடமும் பகிர வேண்டாம்.", "hi": "ATM PIN, CVV, पासवर्ड या OTP कभी साझा न करें।"}},
        ],
        "fees_verified": "Zero-balance basic features per RBI BSBDA norms; confirm exact terms with your bank.",
        "processing_time_verified": "Depends on bank branch KYC verification.",
        "official_website": "https://www.rbi.org.in/",
        "source_references": [
            {"title": "Reserve Bank of India — Financial Inclusion & BSBDA", "url": "https://www.rbi.org.in/", "last_verified_date": "2026-12-01", "verification_status": "verified_reference"}
        ],
        "verification_status": "sample_demo",
        "last_verified_date": "2026-12-01",
        "is_popular": False,
    },
]

from app.db.official_forms import OFFICIAL_FORM_TEMPLATES

SEED_FORM_TEMPLATES: list[dict[str, Any]] = OFFICIAL_FORM_TEMPLATES


def build_knowledge_documents() -> list[dict[str, Any]]:
    """Generate RAG knowledge chunks directly from the seeded services for verified grounding."""
    docs: list[dict[str, Any]] = []
    for svc in SEED_SERVICES:
        src = svc["source_references"][0] if svc.get("source_references") else {}
        doc_names = ", ".join(d["name"]["en"] for d in svc.get("required_documents", []))
        steps_en = " ".join(f"{s['step']}. {s['title']['en']}: {s['detail']['en']}" for s in svc.get("application_steps", []))
        content = (
            f"Service: {svc['title']['en']} ({svc['title'].get('ta', '')} / {svc['title'].get('hi', '')}). "
            f"Category: {svc['category']}. "
            f"Description: {svc['description']['en']} "
            f"Required documents: {doc_names}. "
            f"Steps: {steps_en} "
            f"Fees: {svc.get('fees_verified', 'Verify on official portal')}. "
            f"Processing: {svc.get('processing_time_verified', 'Verify on official portal')}. "
            f"Official website: {svc.get('official_website', '')}."
        )
        docs.append(
            {
                "id": f"kb-{svc['slug']}",
                "service_slug": svc["slug"],
                "title": svc["title"]["en"],
                "category": svc["category"],
                "content": content,
                "url": src.get("url") or svc.get("official_website"),
                "last_verified_date": src.get("last_verified_date") or svc.get("last_verified_date"),
                "verification_status": src.get("verification_status") or svc.get("verification_status", "sample_demo"),
            }
        )
    return docs
