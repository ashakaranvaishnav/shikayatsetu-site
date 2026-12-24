# -*- coding: utf-8 -*-
"""Generate the static pages for ShikayatSetu.in from the data inside index.html.

Run from the repo root:   python3 tools/build_pages.py
Needs: Python 3 and Node.js (Node is only used to read the data block in index.html).

Output: site.css, privacy/contact/about pages, one page per category (English in the
root, Hindi under /hi/), sitemap.xml and robots.txt.

LAUNCH SWITCH: INDEXABLE = True keeps every generated page hidden from Google
(noindex), matching index.html. When you are ready to go public, remove the noindex tag
from index.html, set INDEXABLE = True below, and run this script again.
"""
import html, json, os, re, subprocess, sys
from urllib.parse import quote

INDEXABLE = True
SITE = "https://shikayatsetu.in"
UPDATED_EN = "22 December 2026"
UPDATED_HI = "22 दिसंबर 2026"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
src = open("index.html", encoding="utf8").read()

# ---------- read data from index.html ----------
NODE = r"""
const fs=require('fs');
const t=fs.readFileSync('index.html','utf8').replace(/data:[a-z\/+\-]+;base64,[A-Za-z0-9+\/=]+/g,'D');
const m=t.match(/<script>\n\/\/ ShikayatSetu[\s\S]*?<\/script>/)[0].replace(/<\/?script>/g,'');
const w={};new Function('window',m)(w);
const h=t.match(/window\.HI = ([\s\S]*?);\n<\/script>/);
console.log(JSON.stringify({cats:w.CATEGORIES,svcs:w.SERVICES,hot:w.HOTLINES,HI:JSON.parse(h[1])}));
"""
data = json.loads(subprocess.check_output(["node", "-e", NODE]))
CATS, SVCS, HOT, HI = data["cats"], data["svcs"], data["hot"], data["HI"]
KEY = re.search(r'WEB3FORMS_KEY="([^"]*)"', src).group(1)
CSS = re.search(r"<style>([\s\S]*?)</style>", src).group(1)
UI = HI["ui"]

E = html.escape

def hi_svc(s, f):
    h = HI["svc"].get(s["name"])
    key = {"name": "n", "department": "dep", "desc": "d"}[f]
    return h[key] if h else s[f]

# ---------- extra CSS for static pages ----------
EXTRA = """
/* static pages */
.crumbs{font-size:.9rem;color:var(--muted);margin:18px 0 0}
.crumbs a{color:var(--muted)}
.prose{max-width:70ch}
.prose h1{max-width:none}
.prose h2{font-size:1.2rem;margin:28px 0 6px}
.prose p,.prose li{margin:8px 0}
.langlink{font:inherit;font-size:.85rem;padding:4px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);text-decoration:none;font-weight:700}
.flinks{display:flex;flex-wrap:wrap;gap:6px 18px;margin:0 0 14px}
.flinks a{color:var(--ink)}
.cform label{display:block;font-weight:700;margin:14px 0 4px}
.cform input,.cform textarea{width:100%;max-width:560px;font:inherit;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink)}
.cform .cta{margin-top:16px}
.othercats{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 0;padding:0;list-style:none}
.othercats a{display:inline-block;padding:6px 12px;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);text-decoration:none;font-size:.9rem}
.othercats a:hover{border-color:var(--accent);color:var(--accent)}
.safe2{margin:28px 0 0;padding:14px 18px;border:1px solid var(--line);border-radius:10px;background:var(--card)}
html[lang="hi"] body{line-height:1.7}
.tools{margin-left:auto;width:auto}
main .prose h2{font-size:1.2rem!important;margin:28px 0 6px!important}
main .prose h2::before{display:none!important}
.tools .langlink{background:var(--accent);color:#fff;border-color:var(--accent);padding:7px 16px;font-size:.95rem}
.tools .langlink:hover{background:var(--accent-d)}
"""

# ---------- chrome text ----------
CH = {
 "en": {
  "notice": "ShikayatSetu.in is an independent directory. It is not a government website.",
  "tag": "One place to find official government complaint portals",
  "home": "Home", "cats": "Categories", "privacy": "Privacy Policy", "contact": "Contact", "about": "About",
  "other_lang": "हिन्दी", "other_lang_label": "हिन्दी में देखें",
  "crumb_home": "Home", "crumb_cats": "Categories",
  "other_cats": "Other categories",
  "official_site": "Official site: ", "confirmed": "Official address confirmed on ", "pending": "Official address check pending",
  "open": "Open official portal", "report": "Report a problem with this link",
  "count1": "1 portal listed", "countn": "{n} portals listed",
  "safe_h": "Stay safe",
  "safe_p": "Never share your OTP, PIN, password or card details with anyone who offers to \"help\" with your complaint. ShikayatSetu.in does not file complaints for you and does not ask for money or personal details. In an emergency, call 112. For online money fraud, call 1930 as soon as possible.",
  "disc": "ShikayatSetu.in is an independent directory and is not a government website. Always check that the address in your browser matches the official website shown on the card.",
  "empty": "No portals are listed in this category yet. We add a portal only after checking its official address.",
  "footer": "© 2026 ShikayatSetu.in. An independent project by Ashkaran Vaishnav. Not a government website. Websites change, so always check the address in your browser.",
  "title_cat": "{name} complaint portals - ShikayatSetu.in",
  "desc_cat": "Official government complaint portals for {lower}. Find the right official website to file your complaint. ShikayatSetu.in is an independent directory, not a government website.",
 },
 "hi": {
  "notice": UI["ShikayatSetu.in is an independent directory. It is not a government website."],
  "tag": UI["One place to find official government complaint portals"],
  "home": "होम", "cats": "श्रेणियां", "privacy": "गोपनीयता नीति", "contact": "संपर्क", "about": "परिचय",
  "other_lang": "English", "other_lang_label": "View in English",
  "crumb_home": "होम", "crumb_cats": "श्रेणियां",
  "other_cats": "अन्य श्रेणियां",
  "official_site": UI["Official site: "], "confirmed": UI["Official address confirmed on "], "pending": UI["Official address check pending"],
  "open": UI["Open official portal"], "report": UI["Report a problem with this link"],
  "count1": "1 पोर्टल सूचीबद्ध", "countn": "{n} पोर्टल सूचीबद्ध",
  "safe_h": "सुरक्षित रहें",
  "safe_p": "आपकी शिकायत में \"मदद\" की पेशकश करने वाले किसी भी व्यक्ति को अपना OTP, PIN, पासवर्ड या कार्ड की जानकारी कभी न बताएं। ShikayatSetu.in आपकी तरफ़ से शिकायत दर्ज नहीं करता और पैसे या निजी जानकारी नहीं मांगता। आपातकाल में 112 पर कॉल करें। ऑनलाइन पैसों की धोखाधड़ी में जल्द से जल्द 1930 पर कॉल करें।",
  "disc": "ShikayatSetu.in एक स्वतंत्र निर्देशिका है और सरकारी वेबसाइट नहीं है। हमेशा जांच लें कि आपके ब्राउज़र का पता कार्ड पर दिखाई गई आधिकारिक वेबसाइट से मेल खाता है।",
  "empty": "इस श्रेणी में अभी कोई पोर्टल सूचीबद्ध नहीं है। हम पोर्टल तभी जोड़ते हैं जब उसका आधिकारिक पता जांच लिया जाता है।",
  "footer": "© 2026 ShikayatSetu.in. Ashkaran Vaishnav की एक स्वतंत्र परियोजना। यह सरकारी वेबसाइट नहीं है। वेबसाइटें बदलती रहती हैं, इसलिए हमेशा अपने ब्राउज़र में पता जांच लें।",
  "title_cat": "{name} शिकायत पोर्टल - ShikayatSetu.in",
  "desc_cat": "{name}: आधिकारिक सरकारी शिकायत पोर्टल। अपनी शिकायत दर्ज करने के लिए सही आधिकारिक वेबसाइट खोजें। ShikayatSetu.in एक स्वतंत्र निर्देशिका है, सरकारी वेबसाइट नहीं।",
 },
}

# ---------- long text pages ----------
PRIVACY = {
 "en": {
  "title": "Privacy Policy",
  "desc": "How ShikayatSetu.in handles information: what we collect, what your browser stores, and how advertising works.",
  "body": """
<p>Last updated: {updated}</p>
<h2>1. Who we are</h2>
<p>ShikayatSetu.in is an independent directory that helps people in India find the official government website for their complaint. It is run by Ashkaran Vaishnav. It is not a government website and is not connected to the Government of India or any state government.</p>
<h2>2. What we do not collect</h2>
<p>We do not have accounts or logins. We do not collect, file or track complaints. We never ask for OTPs, passwords, Aadhaar or PAN numbers, card details, or money. You file your complaint on the official government website, not here.</p>
<h2>3. What is stored in your browser</h2>
<p>If you choose English or Hindi, the site remembers your choice in your browser (local storage) so it can show the same language next time. This stays on your device and is not sent to us.</p>
<h2>4. Forms on this site</h2>
<p>When you use "Report a broken link" or the contact form, the details you type (for example the portal name, the link, your message, and your name and email if you give them) are sent to us through Web3Forms, a third-party form service, and delivered to our inbox. We use them only to check links, fix errors and reply to you. Please do not put phone numbers, Aadhaar numbers, passwords or other sensitive details in these forms.</p>
<h2>5. Hosting and server logs</h2>
<p>This website is hosted on GitHub Pages. Like most web hosts, GitHub may record technical details such as your IP address and browser type when you visit. We do not receive or control this data. See GitHub's privacy statement for details.</p>
<h2>6. Links to other websites</h2>
<p>Our cards link to official government and regulator websites. Once you leave ShikayatSetu.in, that website's own privacy policy applies. We are not responsible for what other websites do with your information.</p>
<h2>7. Advertising</h2>
<p>This website may show advertisements, for example from Google AdSense or other advertising partners. Advertising partners may use cookies or similar technologies to show ads based on your visits to this and other websites. Google's use of advertising cookies lets it and its partners show ads to you based on your visit to this site and other sites on the internet. You can manage or opt out of personalised advertising at <a href="https://adssettings.google.com" rel="noopener noreferrer">Google Ads Settings</a> or at <a href="https://www.aboutads.info" rel="noopener noreferrer">aboutads.info</a>.</p>
<p>Advertising, if shown, does not change which portals we list or the order in which we show them. Ads are not endorsed by us and are never official portals. Always use the "Open official portal" button on a card, and check that the address in your browser matches the official website shown.</p>
<h2>8. Children</h2>
<p>This website is for general public information and is not directed at children.</p>
<h2>9. Your choices</h2>
<p>You can clear your browser data at any time to remove the language setting. If you sent us something through a form and want it deleted, contact us using the details on our <a href="{contact}">Contact page</a>.</p>
<h2>10. Changes to this policy</h2>
<p>We may update this policy from time to time. The date at the top shows when it was last changed.</p>
<h2>11. Contact</h2>
<p>For questions about this policy, please use our <a href="{contact}">Contact page</a>.</p>
""",
 },
 "hi": {
  "title": "गोपनीयता नीति",
  "desc": "ShikayatSetu.in जानकारी को कैसे संभालता है: हम क्या एकत्र करते हैं, आपका ब्राउज़र क्या सहेजता है, और विज्ञापन कैसे काम करते हैं।",
  "body": """
<p>अंतिम अपडेट: {updated}</p>
<h2>1. हम कौन हैं</h2>
<p>ShikayatSetu.in एक स्वतंत्र निर्देशिका है जो भारत में लोगों को उनकी शिकायत के लिए आधिकारिक सरकारी वेबसाइट खोजने में मदद करती है। इसे Ashkaran Vaishnav चलाते हैं। यह सरकारी वेबसाइट नहीं है और इसका भारत सरकार या किसी राज्य सरकार से कोई संबंध नहीं है।</p>
<h2>2. हम क्या एकत्र नहीं करते</h2>
<p>यहां कोई अकाउंट या लॉगिन नहीं है। हम शिकायतें न तो एकत्र करते हैं, न दर्ज करते हैं, न ट्रैक करते हैं। हम OTP, पासवर्ड, आधार या पैन नंबर, कार्ड की जानकारी या पैसे कभी नहीं मांगते। आप अपनी शिकायत आधिकारिक सरकारी वेबसाइट पर दर्ज करते हैं, यहां नहीं।</p>
<h2>3. आपके ब्राउज़र में क्या सहेजा जाता है</h2>
<p>यदि आप अंग्रेज़ी या हिन्दी चुनते हैं, तो साइट आपकी पसंद आपके ब्राउज़र (लोकल स्टोरेज) में याद रखती है, ताकि अगली बार वही भाषा दिखे। यह आपके डिवाइस पर ही रहती है और हमें नहीं भेजी जाती।</p>
<h2>4. इस साइट के फ़ॉर्म</h2>
<p>जब आप "खराब लिंक की सूचना दें" या संपर्क फ़ॉर्म का उपयोग करते हैं, तो आपके लिखे विवरण (जैसे पोर्टल का नाम, लिंक, आपका संदेश, और यदि आप दें तो आपका नाम और ईमेल) Web3Forms नाम की तीसरे पक्ष की फ़ॉर्म सेवा के ज़रिए हमारे इनबॉक्स में पहुंचते हैं। हम इनका उपयोग केवल लिंक जांचने, गलतियां सुधारने और आपको जवाब देने के लिए करते हैं। कृपया इन फ़ॉर्म में फ़ोन नंबर, आधार नंबर, पासवर्ड या अन्य संवेदनशील जानकारी न लिखें।</p>
<h2>5. होस्टिंग और सर्वर लॉग</h2>
<p>यह वेबसाइट GitHub Pages पर होस्ट की गई है। अधिकांश वेब होस्ट की तरह, GitHub आपके विज़िट के समय आपका आईपी पता और ब्राउज़र प्रकार जैसी तकनीकी जानकारी दर्ज कर सकता है। यह डेटा हमें नहीं मिलता और हमारे नियंत्रण में नहीं है। विवरण के लिए GitHub का गोपनीयता विवरण देखें।</p>
<h2>6. अन्य वेबसाइटों के लिंक</h2>
<p>हमारे कार्ड आधिकारिक सरकारी और नियामक वेबसाइटों से जुड़ते हैं। ShikayatSetu.in छोड़ने के बाद उस वेबसाइट की अपनी गोपनीयता नीति लागू होती है। अन्य वेबसाइटें आपकी जानकारी के साथ क्या करती हैं, इसकी ज़िम्मेदारी हमारी नहीं है।</p>
<h2>7. विज्ञापन</h2>
<p>इस वेबसाइट पर विज्ञापन दिखाए जा सकते हैं, उदाहरण के लिए Google AdSense या अन्य विज्ञापन भागीदारों के। विज्ञापन भागीदार इस और अन्य वेबसाइटों पर आपके विज़िट के आधार पर विज्ञापन दिखाने के लिए कुकीज़ या ऐसी ही तकनीकों का उपयोग कर सकते हैं। Google विज्ञापन कुकीज़ का उपयोग करके अपने भागीदारों के साथ इस साइट और इंटरनेट की अन्य साइटों पर आपके विज़िट के आधार पर आपको विज्ञापन दिखा सकता है। आप <a href="https://adssettings.google.com" rel="noopener noreferrer">Google Ads Settings</a> या <a href="https://www.aboutads.info" rel="noopener noreferrer">aboutads.info</a> पर वैयक्तिकृत विज्ञापन प्रबंधित या बंद कर सकते हैं।</p>
<p>विज्ञापन, यदि दिखाए जाएं, तो इससे यह नहीं बदलता कि हम कौन से पोर्टल सूचीबद्ध करते हैं या किस क्रम में दिखाते हैं। विज्ञापनों का हम समर्थन नहीं करते और वे कभी आधिकारिक पोर्टल नहीं होते। हमेशा कार्ड पर दिए "आधिकारिक पोर्टल खोलें" बटन का उपयोग करें, और जांच लें कि आपके ब्राउज़र का पता दिखाई गई आधिकारिक वेबसाइट से मेल खाता है।</p>
<h2>8. बच्चे</h2>
<p>यह वेबसाइट आम जनता की जानकारी के लिए है और बच्चों के लिए नहीं बनाई गई है।</p>
<h2>9. आपके विकल्प</h2>
<p>भाषा की सेटिंग हटाने के लिए आप कभी भी अपना ब्राउज़र डेटा साफ़ कर सकते हैं। यदि आपने फ़ॉर्म के ज़रिए हमें कुछ भेजा है और उसे हटवाना चाहते हैं, तो हमारे <a href="{contact}">संपर्क पेज</a> पर दिए विवरण से हमसे संपर्क करें।</p>
<h2>10. इस नीति में बदलाव</h2>
<p>हम समय-समय पर इस नीति को अपडेट कर सकते हैं। ऊपर की तारीख बताती है कि इसे आखिरी बार कब बदला गया।</p>
<h2>11. संपर्क</h2>
<p>इस नीति के बारे में सवालों के लिए कृपया हमारे <a href="{contact}">संपर्क पेज</a> का उपयोग करें।</p>
""",
 },
}

ABOUT = {
 "en": {
  "title": "About ShikayatSetu.in",
  "desc": "ShikayatSetu.in is an independent directory that helps people find the official Indian government complaint portal for their problem.",
  "body": """
<p>ShikayatSetu.in is an independent directory, run by Ashkaran Vaishnav, that helps people find the official government website for their complaint. It is not affiliated with the Government of India or any state government.</p>
<h2>What we do</h2>
<p>Many people lose time or fall for fake websites when they search for where to complain. We list official complaint portals by category, show each portal's official website address, and send you to the government website, where you file the complaint yourself.</p>
<h2>What we do not do</h2>
<p>We do not collect, file or track complaints. We never ask for OTPs, passwords, Aadhaar or PAN numbers, or fees. We cannot follow up on an individual complaint. Use the complaint number you get on the official portal for that.</p>
<h2>How we check links</h2>
<p>Each card shows the date its official address was last confirmed against government sources. Websites change, so always check that the address in your browser matches the one shown on the card. If a link is dead, wrong or not official, please tell us on the <a href="{contact}">Contact page</a>.</p>
<h2>Independence and advertising</h2>
<p>This website may be supported by advertising. Advertising, if shown, does not change which portals we list or the order in which we show them. See our <a href="{privacy}">Privacy Policy</a> for how advertising works.</p>
""",
 },
 "hi": {
  "title": "ShikayatSetu.in के बारे में",
  "desc": "ShikayatSetu.in एक स्वतंत्र निर्देशिका है जो लोगों को उनकी समस्या के लिए आधिकारिक भारतीय सरकारी शिकायत पोर्टल खोजने में मदद करती है।",
  "body": """
<p>ShikayatSetu.in एक स्वतंत्र निर्देशिका है, जिसे Ashkaran Vaishnav चलाते हैं और जो लोगों को उनकी शिकायत के लिए आधिकारिक सरकारी वेबसाइट खोजने में मदद करती है। इसका भारत सरकार या किसी राज्य सरकार से कोई संबंध नहीं है।</p>
<h2>हम क्या करते हैं</h2>
<p>शिकायत कहां करनी है, यह खोजते समय कई लोग समय गंवाते हैं या नकली वेबसाइटों के झांसे में आ जाते हैं। हम आधिकारिक शिकायत पोर्टल श्रेणी के अनुसार सूचीबद्ध करते हैं, हर पोर्टल का आधिकारिक वेबसाइट पता दिखाते हैं, और आपको सरकारी वेबसाइट पर भेजते हैं, जहां आप खुद शिकायत दर्ज करते हैं।</p>
<h2>हम क्या नहीं करते</h2>
<p>हम शिकायतें न तो एकत्र करते हैं, न दर्ज करते हैं, न ट्रैक करते हैं। हम OTP, पासवर्ड, आधार या पैन नंबर, या शुल्क कभी नहीं मांगते। हम किसी व्यक्तिगत शिकायत का फ़ॉलो-अप नहीं कर सकते। इसके लिए आधिकारिक पोर्टल पर मिले शिकायत नंबर का उपयोग करें।</p>
<h2>हम लिंक कैसे जांचते हैं</h2>
<p>हर कार्ड पर वह तारीख दिखाई जाती है जब उसका आधिकारिक पता सरकारी स्रोतों से मिलाकर पुष्ट किया गया था। वेबसाइटें बदलती रहती हैं, इसलिए हमेशा जांच लें कि आपके ब्राउज़र का पता कार्ड पर दिखाए गए पते से मेल खाता है। यदि कोई लिंक बंद है, गलत है या आधिकारिक नहीं है, तो कृपया <a href="{contact}">संपर्क पेज</a> पर हमें बताएं।</p>
<h2>स्वतंत्रता और विज्ञापन</h2>
<p>इस वेबसाइट को विज्ञापनों से सहयोग मिल सकता है। विज्ञापन, यदि दिखाए जाएं, तो इससे यह नहीं बदलता कि हम कौन से पोर्टल सूचीबद्ध करते हैं या किस क्रम में दिखाते हैं। विज्ञापन कैसे काम करते हैं, यह जानने के लिए हमारी <a href="{privacy}">गोपनीयता नीति</a> देखें।</p>
""",
 },
}

CONTACT = {
 "en": {
  "title": "Contact us",
  "desc": "Contact ShikayatSetu.in to report a broken or wrong link, suggest a portal, or ask a question.",
  "intro": "Use this form to report a broken or wrong link, suggest an official portal we should check, send a correction, or ask a question.",
  "warn": "We cannot file or follow up your individual complaint. Please use the official portal for that. Do not write OTPs, passwords, Aadhaar numbers, phone numbers or card details here.",
  "name": "Your name (optional)", "email": "Your email (optional, needed if you want a reply)", "msg": "Message",
  "send": "Send message", "sending": "Sending...",
  "ok": "Thank you. Your message was sent.",
  "fail": "Sorry, the message could not be sent. Please try again later.",
  "net": "Sorry, the message could not be sent. Please check your internet connection and try again.",
  "prefill": "Link problem: ",
 },
 "hi": {
  "title": "हमसे संपर्क करें",
  "desc": "खराब या गलत लिंक की सूचना देने, किसी पोर्टल का सुझाव देने या सवाल पूछने के लिए ShikayatSetu.in से संपर्क करें।",
  "intro": "खराब या गलत लिंक की सूचना देने, कोई आधिकारिक पोर्टल सुझाने जिसे हमें जांचना चाहिए, सुधार भेजने या सवाल पूछने के लिए इस फ़ॉर्म का उपयोग करें।",
  "warn": "हम किसी व्यक्तिगत शिकायत को दर्ज या उसका फ़ॉलो-अप नहीं कर सकते। इसके लिए कृपया आधिकारिक पोर्टल का उपयोग करें। यहां OTP, पासवर्ड, आधार नंबर, फ़ोन नंबर या कार्ड की जानकारी न लिखें।",
  "name": "आपका नाम (वैकल्पिक)", "email": "आपका ईमेल (वैकल्पिक, जवाब चाहिए तो ज़रूरी)", "msg": "संदेश",
  "send": "संदेश भेजें", "sending": "भेजा जा रहा है...",
  "ok": "धन्यवाद। आपका संदेश भेज दिया गया है।",
  "fail": "क्षमा करें, संदेश नहीं भेजा जा सका। कृपया बाद में फिर कोशिश करें।",
  "net": "क्षमा करें, संदेश नहीं भेजा जा सका। कृपया अपना इंटरनेट कनेक्शन जांचें और फिर कोशिश करें।",
  "prefill": "लिंक की समस्या: ",
 },
}

# ---------- helpers ----------
def base(lang):
    return "" if lang == "en" else "/hi"

def url(lang, page):
    """Site-relative URL of a page. page: 'privacy' | 'contact' | 'about' | 'cat:<slug>'"""
    if page.startswith("cat:"):
        return "%s/category/%s.html" % (base(lang), page[4:])
    return "%s/%s.html" % (base(lang), page)

def home(lang):
    return "/?lang=" + lang

def cname(c, lang):
    return HI["cat"][c["slug"]]["n"] if lang == "hi" else c["name"]

def cdesc(c, lang):
    return HI["cat"][c["slug"]]["d"] if lang == "hi" else c["desc"]

def head(lang, title, desc, page, extra_ld=""):
    t = CH[lang]
    other = "hi" if lang == "en" else "en"
    robots = "" if INDEXABLE else '<meta name="robots" content="noindex">\n'
    return """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}<link rel="canonical" href="{site}{path}">
<link rel="alternate" hreflang="{lang}" href="{site}{path}">
<link rel="alternate" hreflang="{other}" href="{site}{opath}">
<link rel="alternate" hreflang="x-default" href="{site}{enpath}">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%2064%2064%22%3E%3Crect%20width=%2264%22%20height=%2264%22%20rx=%2214%22%20fill=%22%23c2410c%22/%3E%3C/svg%3E">
<link rel="stylesheet" href="/site.css">
{ld}</head>
""".format(lang=lang, title=E(title), desc=E(desc), robots=robots, site=SITE, path=url(lang, page),
           other=other, opath=url(other, page), enpath=url("en", page), ld=extra_ld)

def chrome_top(lang, page):
    t = CH[lang]
    other = "hi" if lang == "en" else "en"
    return """<body>
<div class="notice">{notice}</div>
<header>
  <a class="logo" href="{home}" style="text-decoration:none;color:inherit"><svg viewBox="0 0 64 64" width="32" height="32" aria-hidden="true" style="flex:none"><rect width="64" height="64" rx="14" fill="#c2410c"/><g fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"><path d="M10 40 Q32 14 54 40"/><path d="M8 42H56"/><path d="M21 31V42M32 27V42M43 31V42" stroke-width="3"/></g></svg><span>Shikayat<b>Setu</b>.in</span></a>
  <div class="tag">{tag}</div>
  <nav aria-label="Main">
    <a href="{home}">{h}</a>
    <a href="{home}#categories">{c}</a>
    <a href="{about}">{a}</a>
    <a href="{contact}">{ct}</a>
    <a href="{privacy}">{p}</a>
  </nav>
  <div class="tools"><a class="langlink" lang="{other}" hreflang="{other}" href="{oturl}" aria-label="{olabel}">{olang}</a></div>
</header>
<main>
""".format(notice=E(t["notice"]), home=home(lang), tag=E(t["tag"]), h=t["home"], c=t["cats"], a=t["about"], ct=t["contact"], p=t["privacy"],
           about=url(lang, "about"), contact=url(lang, "contact"), privacy=url(lang, "privacy"),
           other=other, oturl=url(other, page), olabel=E(t["other_lang_label"]), olang=t["other_lang"])

def chrome_bottom(lang):
    t = CH[lang]
    return """</main>
<footer>
  <nav class="flinks" aria-label="Footer"><a href="{home}">{h}</a><a href="{about}">{a}</a><a href="{contact}">{ct}</a><a href="{privacy}">{p}</a></nav>
  <div>{footer}</div>
</footer>
</body>
</html>
""".format(home=home(lang), h=t["home"], a=t["about"], ct=t["contact"], p=t["privacy"],
           about=url(lang, "about"), contact=url(lang, "contact"), privacy=url(lang, "privacy"), footer=E(t["footer"]))

def write(path, text):
    full = os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf8").write(text)
    written.append(path)

written = []

def text_page(lang, page, spec):
    t = CH[lang]
    body = spec["body"].format(updated=UPDATED_EN if lang == "en" else UPDATED_HI,
                               contact=url(lang, "contact"), privacy=url(lang, "privacy"))
    out = head(lang, spec["title"] + " - ShikayatSetu.in", spec["desc"], page)
    out += chrome_top(lang, page)
    out += '<p class="crumbs"><a href="%s">%s</a> / %s</p>\n<article class="prose">\n<h1>%s</h1>\n%s\n</article>\n' % (
        home(lang), t["crumb_home"], E(spec["title"]), E(spec["title"]), body)
    out += chrome_bottom(lang)
    write(url(lang, page), out)

def contact_page(lang):
    t = CH[lang]; c = CONTACT[lang]
    msgs = {"sending": c["sending"], "ok": c["ok"], "fail": c["fail"], "net": c["net"]}
    form = """<article class="prose">
<h1>{title}</h1>
<p>{intro}</p>
<p class="meta">{warn}</p>
<form class="cform" id="cf">
  <label for="cn">{name}</label>
  <input id="cn" maxlength="120" autocomplete="name">
  <label for="ce">{email}</label>
  <input id="ce" type="email" maxlength="160" autocomplete="email">
  <label for="cm">{msg}</label>
  <textarea id="cm" rows="6" maxlength="1500" required></textarea>
  <input type="checkbox" id="cb" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
  <button type="submit" class="cta" id="cs_btn">{send}</button>
  <p id="cs" role="status"></p>
</form>
</article>
<script>
(function(){{
  var KEY={key},MSG={msgs},PRE={pre};
  var f=document.getElementById("cf"),st=document.getElementById("cs"),btn=document.getElementById("cs_btn");
  try{{var q=new URLSearchParams(location.search),s=q.get("s"),u=q.get("u");
    if(s)document.getElementById("cm").value=PRE+s+(u?"\\n"+u:"")+"\\n"}}catch(e){{}}
  f.addEventListener("submit",function(ev){{
    ev.preventDefault();btn.disabled=true;st.textContent=MSG.sending;
    fetch("https://api.web3forms.com/submit",{{method:"POST",headers:{{"Content-Type":"application/json",Accept:"application/json"}},
      body:JSON.stringify({{access_key:KEY,subject:"ShikayatSetu contact: "+(document.getElementById("cn").value||"visitor"),from_name:"ShikayatSetu.in",
        name:document.getElementById("cn").value,email:document.getElementById("ce").value,message:document.getElementById("cm").value,botcheck:document.getElementById("cb").checked}})}})
    .then(function(r){{return r.json()}})
    .then(function(d){{if(d&&d.success){{st.textContent=MSG.ok;f.reset()}}else{{st.textContent=MSG.fail}}}})
    .catch(function(){{st.textContent=MSG.net}})
    .then(function(){{btn.disabled=false}});
  }});
}})();
</script>
""".format(title=E(c["title"]), intro=E(c["intro"]), warn=E(c["warn"]), name=E(c["name"]), email=E(c["email"]), msg=E(c["msg"]),
           send=E(c["send"]), key=json.dumps(KEY), msgs=json.dumps(msgs, ensure_ascii=False), pre=json.dumps(c["prefill"], ensure_ascii=False))
    out = head(lang, c["title"] + " - ShikayatSetu.in", c["desc"], "contact")
    out += chrome_top(lang, "contact")
    out += '<p class="crumbs"><a href="%s">%s</a> / %s</p>\n' % (home(lang), t["crumb_home"], E(c["title"]))
    out += form + chrome_bottom(lang)
    write(url(lang, "contact"), out)

def card(s, lang):
    t = CH[lang]
    name = hi_svc(s, "name") if lang == "hi" else s["name"]
    dep = hi_svc(s, "department") if lang == "hi" else s["department"]
    desc = hi_svc(s, "desc") if lang == "hi" else s["desc"]
    level = HI["level"].get(s["level"], s["level"]) if lang == "hi" else s["level"]
    scope = HI["scope"].get(s["scope"], s["scope"]) if lang == "hi" else s["scope"]
    ver = (t["confirmed"] + s["verified_on"]) if s.get("verified_on") else t["pending"]
    rep = "%s?s=%s&u=%s" % (url(lang, "contact"), quote(s["name"]), quote(s["url"], safe=""))
    return """<article class="svc">
  <h3>{name}</h3>
  <div class="meta"><span class="badge">{level}</span>{dep} ({scope})</div>
  <p>{desc}</p>
  <div class="domain">{site}{domain}</div>
  <div class="meta">{ver}</div>
  <a class="go" href="{href}" target="_blank" rel="noopener noreferrer" aria-label="{aria}">{open}</a>
  <a class="rep" href="{rep}">{report}</a>
</article>
""".format(name=E(name), level=E(level), dep=E(dep), scope=E(scope), desc=E(desc), site=E(t["official_site"]), domain=E(s["domain"]),
           ver=E(ver), href=E(s["url"]), open=E(t["open"]), report=E(t["report"]), rep=E(rep),
           aria=E(("नए टैब में %s का आधिकारिक पोर्टल खोलें" % name) if lang == "hi" else ("Open official portal for %s in a new tab" % name)))

def category_page(lang, c):
    t = CH[lang]
    name, desc = cname(c, lang), cdesc(c, lang)
    items = [s for s in SVCS if s["category"] == c["slug"]]
    n = len(items)
    count = t["count1"] if n == 1 else t["countn"].format(n=n)
    title = t["title_cat"].format(name=name)
    mdesc = t["desc_cat"].format(name=name, lower=name.lower())
    page = "cat:" + c["slug"]
    ld = '<script type="application/ld+json">%s</script>\n' % json.dumps({
        "@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": t["crumb_home"], "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": SITE + url(lang, page)}]}, ensure_ascii=False)
    out = head(lang, title, mdesc, page, ld) + chrome_top(lang, page)
    out += '<p class="crumbs"><a href="%s">%s</a> / <a href="%s#categories">%s</a> / %s</p>\n' % (
        home(lang), t["crumb_home"], home(lang), t["crumb_cats"], E(name))
    out += '<h1 style="max-width:none">%s</h1>\n<p class="lead">%s</p>\n<p class="sub">%s</p>\n' % (E(name), E(desc), E(count))
    if items:
        out += '<div class="results">\n' + "".join(card(s, lang) for s in items) + "</div>\n"
    else:
        out += '<div class="empty">%s</div>\n' % E(t["empty"])
    out += '<div class="safe2"><strong>%s</strong><p style="margin:6px 0 0">%s</p></div>\n' % (E(t["safe_h"]), E(t["safe_p"]))
    out += '<h2>%s</h2>\n<ul class="othercats">\n' % E(t["other_cats"])
    for o in CATS:
        if o["slug"] != c["slug"]:
            out += '<li><a href="%s">%s</a></li>\n' % (url(lang, "cat:" + o["slug"]), E(cname(o, lang)))
    out += "</ul>\n"
    out += '<section class="disc" aria-label="Disclaimer"><p>%s</p></section>\n' % E(t["disc"])
    out += chrome_bottom(lang)
    write(url(lang, page), out)

# ---------- build ----------
write("/site.css", CSS.strip() + "\n" + EXTRA)
for lang in ("en", "hi"):
    text_page(lang, "privacy", PRIVACY[lang])
    text_page(lang, "about", ABOUT[lang])
    contact_page(lang)
    for c in CATS:
        category_page(lang, c)

urls = ["/"] + [p for p in written if p.endswith(".html")]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    sm.append("  <url><loc>%s%s</loc></url>" % (SITE, u))
sm.append("</urlset>")
write("/sitemap.xml", "\n".join(sm) + "\n")
write("/robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE)

print("indexable:", INDEXABLE)
print("wrote %d files" % len(written))
