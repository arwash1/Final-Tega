from processing.pipeline import process_text
from sacrebleu.metrics import BLEU, CHRF
 
test_data = [
    ("زار محمد شركة ارامكو في حي السفارات بالرياض",
     "Mohammed visited Aramco in Al-Sefarat district in Riyadh"),
 
    ("اجتمع احمد و خالد و سارة في الرياض",
     "Ahmed, Khalid, and Sara met in Riyadh"),
 
    ("التقى عبدالله مع alex في شركة stc",
     "Abdullah met Alex at STC"),
 
    ("يسكن فهد في حي النرجس بالرياض",
     "Fahad lives in Al-Narjis neighborhood in Riyadh"),
 
    ("مصعب يعيش في تثليث",
     "Musaab lives in Tathlith"),
 
    ("زار علي مدينة الملك عبدالله الاقتصادية",
     "Ali visited King Abdullah Economic City"),
 
    ("قدم خالد طلبا في وزارة الداخلية بالرياض",
     "Khalid applied at the Ministry of Interior in Riyadh"),
 
    ("ذهب عبدالله الى مستشفى الملك فيصل",
     "Abdullah went to King Faisal Hospital"),
 
    ("تدرس ريم في جامعة الملك سعود",
     "Reem studies at King Saud University"),
 
    ("يسكن علي في محايل عسير",
     "Ali lives in Muhayil Asir"),
 
    ("عمل احمد في شركة سابك بالرياض",
     "Ahmed works at SABIC in Riyadh"),
 
    ("زار خالد مدينة جدة",
     "Khalid visited Jeddah city"),
 
    ("انتقل فهد الى الدمام",
     "Fahad moved to Dammam"),
 
    ("اجتمع محمد مع جون في الرياض",
     "Mohammed met John in Riyadh"),
 
    ("يعمل عبدالله في شركة microsoft",
     "Abdullah works at Microsoft"),
 
    ("سافرت سارة الى باريس",
     "Sara traveled to Paris"),
 
    ("يسكن يوسف في حي الروضة بجدة",
     "Yousef lives in Al-Rawdah neighborhood in Jeddah"),
 
    ("زار احمد جامعة الملك فهد للبترول والمعادن",
     "Ahmed visited King Fahd University of Petroleum and Minerals"),
 
    ("انتقل خالد للعمل في شركة google",
     "Khalid moved to work at Google"),
 
    ("ولد علي في المدينة المنورة",
     "Ali was born in Al-Madinah Al-Munawwarah"),
 
    ("اجتمع ناصر مع adi في شركة stc بالرياض",
     "Nasser met Adi at STC in Riyadh"),
 
    ("سكنت نورة في حي الياسمين بالرياض",
     "Noura lived in Al-Yasmin neighborhood in Riyadh"),
 
    ("زار مشعل محافظة الافلاج",
     "Mishal visited Al-Aflaj governorate"),
 
    ("يعيش سعد في منطقة عسير",
     "Saad lives in Asir region"),
 
    ("مر عمر بطريق الملك فهد بالرياض",
     "Omar passed by King Fahd Road in Riyadh"),
 
    ("ذهبت ريم الى مستشفى سليمان الحبيب",
     "Reem went to Sulaiman Al-Habib Hospital"),
 
    ("استقبلت جامعة الاميرة نورة الطالبة سارة",
     "Princess Nourah University welcomed the student Sara"),
 
    ("زار خالد البنك الاهلي في جدة",
     "Khalid visited Al-Ahli Bank in Jeddah"),
 
    ("عمل يوسف لدى هيئة الزكاة والضريبة والجمارك",
     "Yousef worked at the Zakat, Tax and Customs Authority"),
 
    ("حضر راكان مؤتمرا في دبي",
     "Rakan attended a conference in Dubai"),
 
    ("سافرت هند الى لندن عبر مطار الملك خالد",
     "Hind traveled to London through King Khalid Airport"),
 
    ("زار بدر قرية رجال المع",
     "Badr visited Rijal Almaa village"),
 
    ("يعمل مازن في بنك الرياض",
     "Mazen works at Riyad Bank"),
 
    ("انتقلت تغريد الى حي النزهة",
     "Taghreed moved to Al-Nuzhah neighborhood"),
 
    ("سكن عبدالله في شارع التحلية بجدة",
     "Abdullah lived on Al-Tahlia Street in Jeddah"),
 
    ("التقى خالد و يوسف في مكة",
     "Khalid and Yousef met in Makkah"),
 
    ("زار فهد المدينة الرياضية",
     "Fahad visited the Sports City"),
 
    ("اجتمع احمد مع mohammed داخل شركة oracle",
     "Ahmed met Mohammed inside Oracle"),
 
    ("ذهبت نورة الى جامعة جدة",
     "Noura went to the University of Jeddah"),
 
    ("زار ريان مستشفى الملك خالد التخصصي",
     "Rayan visited King Khalid Specialist Hospital"),
 
    ("مر تركي بميدان المحكمة",
     "Turki passed by Al-Mahkamah Square"),
 
    ("زار مشاري مؤسسة الملك عبدالعزيز",
     "Mishari visited King Abdulaziz Foundation"),
 
    ("يعيش سلمان في مدينة ابها",
     "Salman lives in Abha city"),
 
    ("ذهب نواف الى طريق الامير سلطان",
     "Nawaf went to Prince Sultan Road"),
 
    ("عملت دانه في شركة adobe",
     "Danah worked at Adobe"),
 
    ("سافرت حنان الى نيويورك",
     "Hanan traveled to New York"),
 
    ("زار عبدالله هيئة الاتصالات والفضاء والتقنية",
     "Abdullah visited the Communications, Space and Technology Commission"),
 
    ("دخل سعد مستشفى قوى الامن",
     "Saad entered Security Forces Hospital"),
 
    ("يعمل فهد في وزارة الصحة",
     "Fahad works at the Ministry of Health"),
 
    ("انتقل علي الى حي العزيزية بمكة",
     "Ali moved to Al-Aziziyah neighborhood in Makkah"),
 
    ("اجتمع يوسف و michael في الرياض",
     "Yousef and Michael met in Riyadh"),
 
    ("تدرس نورة في جامعة الامام محمد بن سعود",
     "Noura studies at Imam Muhammad bin Saud University"),
 
    ("زار خالد و adi مدينة حائل",
     "Khalid and Adi visited Hail city"),
 
    ("استأجر فهد منزلا في حي ظهرة لبن",
     "Fahad rented a house in Dhahrat Laban neighborhood"),
 
    ("زار ريان قرية ذي عين",
     "Rayan visited Dhee Ayn village"),
 
    ("ذهب مشعل الى مستشفى الامير محمد بن عبدالعزيز",
     "Mishal went to Prince Mohammed bin Abdulaziz Hospital"),
 
    ("زار متعب بنك البلاد",
     "Meteb visited Bank Albilad"),
 
    ("انتقل خالد الى منطقة القصيم",
     "Khalid moved to Al-Qassim region"),
 
    ("مر يوسف بمدينة بريدة",
     "Yousef passed by Buraydah city"),
 
    ("عملت ريم لدى شركة ibm",
     "Reem worked at IBM"),
 
    ("سكن احمد في محايل عسير بالقرب من ابها",
     "Ahmed lived in Muhayil Asir near Abha"),
 
    ("ذهب عبدالله الى شارع الملك عبدالعزيز",
     "Abdullah went to King Abdulaziz Street"),
 
    ("التقت سارة مع alex و john في شركة amazon",
     "Sara met Alex and John at Amazon"),
 
    ("زارت نورة مدينة الطائف",
     "Noura visited Taif city"),
 
    ("دخل عمر مستشفى السعودي الالماني",
     "Omar entered Saudi German Hospital"),
 
    ("عملت حنان في بنك الانماء",
     "Hanan worked at Alinma Bank"),
 
    ("زار يوسف مؤسسة مسك",
     "Yousef visited Misk Foundation"),
 
    ("انتقل راكان الى حي الملقا بالرياض",
     "Rakan moved to Al-Malqa neighborhood in Riyadh"),
 
    ("حضر خالد لقاء في الظهران",
     "Khalid attended a meeting in Dhahran"),
 
    ("زار متعب شركة الاتصالات السعودية",
     "Meteb visited Saudi Telecom Company"),
 
    ("زار عبدالله و فهد جامعة الملك عبدالعزيز",
     "Abdullah and Fahad visited King Abdulaziz University"),
 
    ("عمل يوسف في شركة cisco",
     "Yousef worked at Cisco"),
 
    ("انتقلت نورة الى مدينة سكاكا",
     "Noura moved to Sakaka city"),
 
    ("سافر بدر الى مدينة تبوك",
     "Badr traveled to Tabuk city"),
 
    ("مر علي بطريق خريص",
     "Ali passed by Khurais Road"),
 
    ("دخلت ريم مستشفى الدكتور سليمان فقيه",
     "Reem entered Dr. Soliman Fakeeh Hospital"),
 
    ("يعمل احمد في هيئة السوق المالية",
     "Ahmed works at the Capital Market Authority"),
 
    ("زار فهد قرية الحبلة",
     "Fahad visited Al-Habala village"),
 
    ("انتقل يوسف الى حي قرطبة",
     "Yousef moved to Qurtubah neighborhood"),
 
    ("اجتمع عمر مع daniel في جدة",
     "Omar met Daniel in Jeddah"),
 
    ("ذهبت نورة الى منطقة الجوف",
     "Noura went to Al-Jouf region"),
 
    ("مر عبدالله بمطار الملك فهد",
     "Abdullah passed by King Fahd Airport"),
 
    ("سكن خالد في شارع الامير ماجد",
     "Khalid lived on Prince Majed Street"),
 
    ("زار راشد مدينة نجران",
     "Rashed visited Najran city"),
 
    ("عملت سارة لدى شركة hp",
     "Sara worked at HP"),
 
    ("زار يوسف و ibrahim هيئة الهلال الاحمر",
     "Yousef and Ibrahim visited the Red Crescent Authority"),
 
    ("دخل فهد مستشفى الملك عبدالله",
     "Fahad entered King Abdullah Hospital"),
 
    ("انتقل مشعل الى حي لبن",
     "Mishal moved to Laban neighborhood"),
 
    ("عمل عبدالله في بنك الجزيرة",
     "Abdullah worked at Bank Aljazira"),
 
    ("حضر احمد مؤتمرا في ابوظبي",
     "Ahmed attended a conference in Abu Dhabi"),
 
    ("زار نواف وزارة التعليم",
     "Nawaf visited the Ministry of Education"),
 
    ("انتقلت هدى الى حي الشفا بالرياض",
     "Huda moved to Al-Shifa neighborhood in Riyadh"),
 
    ("زار محمد مدينة الخبر",
     "Mohammed visited Khobar city"),
 
    ("سكن يوسف في منطقة حائل",
     "Yousef lived in Hail region"),
 
    ("عملت دانه في شركة dell",
     "Danah worked at Dell"),
 
    ("ذهبت نورة الى مستشفى الحمادي",
     "Noura went to Al-Hammadi Hospital"),
 
    ("حضر عمر اجتماعا في منطقة الرياض",
     "Omar attended a meeting in Riyadh region"),
 
    ("سافر احمد الى واشنطن",
     "Ahmed traveled to Washington"),
 
    ("زار عبدالله طريق الدمام السريع",
     "Abdullah visited Dammam Expressway"),
 
    ("اجتمع فهد و james في شركة meta",
     "Fahad and James met at Meta"),
 
    ("انتقل خالد الى حي الربوة",
     "Khalid moved to Al-Rabwah neighborhood"),
 
    ("عمل يوسف في شركة siemens",
     "Yousef worked at Siemens"),
 
    ("دخل راكان مستشفى المواساة",
     "Rakan entered Al-Mouwasat Hospital"),
 
    ("ذهبت سارة الى قرية العلا",
     "Sara went to AlUla village"),
 
    ("زار علي هيئة الطيران المدني",
     "Ali visited the General Authority of Civil Aviation"),
 
    ("مر خالد بمدينة حفر الباطن",
     "Khalid passed by Hafar Al-Batin city"),
 
    ("عملت حنان في مؤسسة محمد بن سلمان",
     "Hanan worked at Mohammed bin Salman Foundation"),
 
    ("سكنت نورة في حي الرمال",
     "Noura lived in Al-Rimal neighborhood"),
 
    ("زار يوسف جامعة ام القرى",
     "Yousef visited Umm Al-Qura University"),
 
    ("التقى احمد مع peter في الرياض",
     "Ahmed met Peter in Riyadh"),
]
 
 
def evaluate():
    bleu = BLEU(effective_order=True)
    chrf = CHRF()
 
    hypotheses = []
    references  = []
    errors      = []
 
    print(f"🔄 تقييم {len(test_data)} جملة...\n")
 
    for arabic, reference in test_data:
        try:
            result = process_text(arabic)
            hypothesis = result["translation"]
        except Exception as e:
            hypothesis = ""
            errors.append((arabic, str(e)))
 
        hypotheses.append(hypothesis)
        references.append(reference)
 
        print(f"AR : {arabic}")
        print(f"REF: {reference}")
        print(f"HYP: {hypothesis}")
        print()
 
    bleu_score = bleu.corpus_score(hypotheses, [references])
    chrf_score = chrf.corpus_score(hypotheses, [references])
 
    print("=" * 50)
    print(f"BLEU : {bleu_score.score:.2f}")
    print(f"chrF : {chrf_score.score:.2f}")
    print(f"جمل  : {len(test_data)}")
 
    if errors:
        print(f"\n❌ أخطاء ({len(errors)}):")
        for arabic, err in errors:
            print(f"  - {arabic[:40]} → {err}")
 
if __name__ == "__main__":
    import time
    start = time.perf_counter()
    evaluate()
    elapsed = time.perf_counter() - start
    print(f"\nResponse Time: {elapsed:.2f}s")
    print(f"Per sentence: {elapsed/110*1000:.0f}ms")
    