"""Localized fixed messages (have native speakers review every string before pilot)."""
M = {
 "ask_repeat": {
  "en": "Sorry, I could not hear you clearly. Please send your question again.",
  "hi": "क्षमा करें, आपकी आवाज़ साफ़ सुनाई नहीं दी। कृपया अपना सवाल फिर से भेजें।",
  "mr": "क्षमा करा, तुमचा आवाज नीट ऐकू आला नाही. कृपया तुमचा प्रश्न पुन्हा पाठवा."},
 "refuse": {
  "en": "I am not sure about this, so I will not guess. Please call the Kisan Call Centre (1800-180-1551) or your local KVK.",
  "hi": "मुझे इसका पक्का जवाब नहीं पता, इसलिए मैं अंदाज़ा नहीं लगाऊँगा। कृपया किसान कॉल सेंटर (1800-180-1551) या अपने नज़दीकी कृषि विज्ञान केंद्र से पूछें।",
  "mr": "मला याचे खात्रीशीर उत्तर माहीत नाही, म्हणून मी अंदाज करणार नाही. कृपया किसान कॉल सेंटर (1800-180-1551) किंवा जवळच्या कृषी विज्ञान केंद्राशी संपर्क साधा."},
 "dosage": {
  "en": "For medicine or chemical amounts, please ask your KVK or an agriculture officer. A wrong amount can harm your crop and health.",
  "hi": "दवा या रसायन की मात्रा के लिए कृपया अपने कृषि विज्ञान केंद्र या कृषि अधिकारी से पूछें। गलत मात्रा से फसल और सेहत को नुकसान हो सकता है।",
  "mr": "औषध किंवा रसायनाच्या प्रमाणासाठी कृपया कृषी विज्ञान केंद्र किंवा कृषी अधिकाऱ्यांना विचारा. चुकीच्या प्रमाणामुळे पिकाचे आणि आरोग्याचे नुकसान होऊ शकते."},
 "need_state": {
  "en": "Which state or district are you in? Please tell me so I can check the weather advice.",
  "hi": "आप किस राज्य या ज़िले में हैं? बताइए ताकि मैं मौसम की सलाह देख सकूँ।",
  "mr": "तुम्ही कोणत्या राज्यात किंवा जिल्ह्यात आहात? सांगा म्हणजे मी हवामान सल्ला पाहू शकेन."},
 "safety": {
  "en": "Safety note: this is general information. Check with your KVK before using any chemical.",
  "hi": "सावधानी: यह सामान्य जानकारी है। कोई भी रसायन इस्तेमाल करने से पहले अपने केवीके से पूछें।",
  "mr": "सावधानता: ही सामान्य माहिती आहे. कोणतेही रसायन वापरण्यापूर्वी कृषी विज्ञान केंद्राचा सल्ला घ्या."},
 "source": {"en": "Source", "hi": "स्रोत", "mr": "स्रोत"},
 "price": {
  "en": "{crop} modal price at {market} market is Rs {price} per quintal, as of {date}.",
  "hi": "{crop} का भाव {market} मंडी में {price} रुपये प्रति क्विंटल है, दिनांक {date} के अनुसार।",
  "mr": "{crop} चा भाव {market} बाजारात {price} रुपये प्रति क्विंटल आहे, दिनांक {date} नुसार."},
 "weather": {
  "en": "Weather for {state}: {summary}, as of {date}.",
  "hi": "{state} का मौसम: {summary}, दिनांक {date} के अनुसार।",
  "mr": "{state} चे हवामान: {summary}, दिनांक {date} नुसार."},
}
def msg(key, lang, **kw):
    return M[key].get(lang, M[key]["en"]).format(**kw)
