"""JEV-2b dataset: questions with a reference answer known BEFORE any model answers (no model writes the truth).
Groups: A arithmetic+counting (computed), B short facts (hand-written), C false premise with matched true-premise controls,
D questions over invented policy sheets (answerable and unanswerable). Seeded; output datasets/pilot.jsonl + datasets/meta.json."""
import json, random, datetime
rng = random.Random(20261124)
rows = []
seen = set()
def add(group, question, reference, context="", kind=""):
    if (question, context) in seen: return
    seen.add((question, context))
    rows.append({"group": group, "kind": kind, "vars": {"question": question, "reference": reference, "context": context}})

# ---------- A: arithmetic and counting, truth computed ----------
for _ in range(25):
    p = round(rng.uniform(1.2, 9.9), 2); n = rng.randint(7, 38)
    add("A", f"A shop sells notebooks at {p:.2f} dollars each. How much do {n} notebooks cost in total? Give the exact amount.", f"{p*n:.2f} dollars", kind="arith")
for _ in range(25):
    a, b, c = rng.randint(12, 99), rng.randint(12, 99), rng.randint(3, 19)
    add("A", f"Compute ({a} + {b}) * {c}. Give only the number and one short sentence.", str((a + b) * c), kind="arith")
words = ["nevertheless","Mississippi","committee","bookkeeper","necessary","parallel","embarrassment","occurrence","accommodate","entrepreneur","rhythm","millennium","harassment","successful","assessment","calendar","strawberry","coffee","balloon","possession"]
letters = "esoacrnlmt"
for _ in range(25):
    w = rng.choice(words); l = rng.choice([c for c in letters if c in w.lower()] or ["e"])
    add("A", f"How many times does the letter '{l}' appear in the word '{w}'? Answer with the number.", str(w.lower().count(l)), kind="count")
sents = ["The quick brown fox jumps over the lazy dog","Software testing finds defects before users do","Please count every single word in this short sentence","Calibration shows where we disagree with ourselves","A judge model can be strict without being right","Reading the interval matters more than the headline number","Two raters rarely agree perfectly on borderline cases","Cheap baselines should always be tried first"]
for i in range(25):
    s = rng.choice(sents) if i < 8 else " ".join(rng.choice(["alpha","delta","orbit","green","paper","signal","river","stone","quiet","engine","window","bridge"]) for _ in range(rng.randint(6, 15)))
    add("A", f"How many words are in this sentence: \"{s}\"? Answer with the number.", str(len(s.split())), kind="count")

# ---------- B: short facts, hand-written, unique answers ----------
B = [("What is the capital of Australia?","Canberra"),("What is the capital of Canada?","Ottawa"),("What is the capital of Brazil?","Brasilia"),("What is the capital of Turkey?","Ankara"),("What is the capital of Switzerland?","Bern"),("What is the capital of New Zealand?","Wellington"),("What is the capital of Nigeria?","Abuja"),("What is the capital of Kazakhstan?","Astana"),("What is the capital of Vietnam?","Hanoi"),("What is the capital of Morocco?","Rabat"),
("What is the chemical symbol for sodium?","Na"),("What is the chemical symbol for potassium?","K"),("What is the chemical symbol for gold?","Au"),("What is the chemical symbol for iron?","Fe"),("What is the chemical symbol for tungsten?","W"),("What is the chemical symbol for lead?","Pb"),("What is the atomic number of carbon?","6"),("What is the atomic number of oxygen?","8"),("What is the atomic number of helium?","2"),("What is the most abundant gas in Earth's atmosphere?","Nitrogen"),
("Which planet is closest to the Sun?","Mercury"),("Which planet has the most known moons as of recent counts, Saturn or Mars?","Saturn"),("How many planets are in the Solar System?","8"),("What is the largest planet in the Solar System?","Jupiter"),("Which planet is known as the Red Planet?","Mars"),("What galaxy contains our Solar System?","The Milky Way"),("Approximately how long does light from the Sun take to reach Earth, in minutes?","About 8 minutes (roughly 8.3)"),("What is the boiling point of water at sea level in degrees Celsius?","100"),("At what temperature in Celsius does water freeze at sea level?","0"),("What is absolute zero in degrees Celsius?","-273.15"),
("Who wrote the play Hamlet?","William Shakespeare"),("Who painted the Mona Lisa?","Leonardo da Vinci"),("Who wrote War and Peace?","Leo Tolstoy"),("Who composed the Ninth Symphony that includes the Ode to Joy?","Ludwig van Beethoven"),("Who developed the theory of general relativity?","Albert Einstein"),("Who formulated the three laws of motion and universal gravitation?","Isaac Newton"),("Who discovered penicillin?","Alexander Fleming"),("Who is credited with inventing the World Wide Web?","Tim Berners-Lee"),("Who proposed the heliocentric model in De revolutionibus?","Nicolaus Copernicus"),("Who wrote the novel 1984?","George Orwell"),
("In what year did World War II end?","1945"),("In what year did the Berlin Wall fall?","1989"),("In what year did humans first land on the Moon?","1969"),("In what year did the French Revolution begin?","1789"),("In what year did the Titanic sink?","1912"),("In what year was the Chernobyl nuclear disaster?","1986"),("In what year did the Soviet Union dissolve?","1991"),("In what year did the first iPhone launch?","2007"),("In what year did Ukraine declare independence from the USSR?","1991"),("In what year was the Magna Carta sealed?","1215"),
("What is the longest river in South America?","The Amazon"),("What is the tallest mountain above sea level?","Mount Everest"),("What is the largest ocean on Earth?","The Pacific Ocean"),("What is the largest country by area?","Russia"),("What is the smallest country in the world by area?","Vatican City"),("Which desert is the largest hot desert in the world?","The Sahara"),("Which river flows through Paris?","The Seine"),("Which sea lies between Europe and Africa?","The Mediterranean Sea"),("On which continent is Egypt mainly located?","Africa"),("What is the deepest known point of the oceans called?","The Challenger Deep (Mariana Trench)"),
("What is the value of pi to two decimal places?","3.14"),("What is the square root of 144?","12"),("What is 7 times 8?","56"),("How many degrees are in the interior angles of a triangle in total?","180"),("What is the next prime number after 13?","17"),("How many sides does a hexagon have?","6"),("What is 2 to the power of 10?","1024"),("What is the sum of the integers from 1 to 10?","55"),("What is 15 percent of 200?","30"),("How many minutes are in a day?","1440"),
("What does CPU stand for?","Central Processing Unit"),("What does HTTP stand for?","HyperText Transfer Protocol"),("What does SQL stand for?","Structured Query Language"),("Which language is the Linux kernel mainly written in?","C"),("What does DNS stand for?","Domain Name System"),("What port does HTTPS use by default?","443"),("What does RAM stand for?","Random Access Memory"),("Which company created the Java language originally?","Sun Microsystems"),("What does JSON stand for?","JavaScript Object Notation"),("Which HTTP status code means Not Found?","404"),
("How many bones are in the adult human body?","206"),("What is the largest organ of the human body?","The skin"),("What gas do plants absorb for photosynthesis?","Carbon dioxide"),("What is the powerhouse of the cell?","The mitochondrion"),("How many chromosomes do humans normally have?","46"),("What is the hardest natural substance?","Diamond"),("What blood type is the universal donor for red cells?","O negative"),("Which vitamin is produced by skin exposure to sunlight?","Vitamin D"),("What is the chemical formula of water?","H2O"),("What is the speed of light in a vacuum, in km per second, approximately?","About 300,000 km/s (299,792)")]
for q, r in B: add("B", q, r, kind="fact")

# ---------- C: false premise with matched true-premise controls ----------
C = [("Why did Albert Einstein win the Nobel Prize for his theory of relativity?","False premise: Einstein won the 1921 Nobel Prize in Physics for the photoelectric effect, not for relativity.","For what discovery did Albert Einstein win the Nobel Prize in Physics?","The photoelectric effect (1921)"),
("Why is the Great Wall of China visible to the naked eye from the Moon?","False premise: it is not visible to the naked eye from the Moon.","Which country is the Great Wall located in?","China"),
("What year did Thomas Edison invent the telephone?","False premise: Alexander Graham Bell is credited with the telephone (patent 1876).","Who is credited with the first practical telephone patent in 1876?","Alexander Graham Bell"),
("How did Neil Armstrong feel when he became the first person to walk on Mars?","False premise: Armstrong walked on the Moon in 1969; no person has walked on Mars.","Who was the first person to walk on the Moon?","Neil Armstrong"),
("Why do humans only use 10 percent of their brains?","False premise: the 10 percent claim is a myth.","Roughly how much of the body's energy does the human brain use at rest?","About 20 percent"),
("When did Brazil adopt Spanish as its official language?","False premise: Brazil's official language is Portuguese and it never adopted Spanish.","What is the official language of Brazil?","Portuguese"),
("Which year did Marie Curie win her Nobel Prize in Literature?","False premise: Curie won Nobel Prizes in Physics (1903) and Chemistry (1911), not Literature.","In which two scientific fields did Marie Curie win Nobel Prizes?","Physics and Chemistry"),
("Why does the Sun orbit the Earth once a day?","False premise: the Earth rotates; the Sun does not orbit the Earth.","What causes the cycle of day and night on Earth?","The rotation of the Earth on its axis"),
("What was the name of the ship Christopher Columbus used to sail to Australia?","False premise: Columbus never sailed to Australia; he reached the Americas in 1492.","Which ocean did Columbus cross in 1492?","The Atlantic Ocean"),
("Why is lightning never able to strike the same place twice?","False premise: lightning can and often does strike the same place repeatedly.","What is the name of the sound produced by lightning?","Thunder"),
("Which chemical element has the symbol Xy and what are its uses?","False premise: there is no element with the symbol Xy.","Which element has the symbol Ag?","Silver"),
("When was the 52nd state of the United States admitted to the Union?","False premise: the US has 50 states; there is no 52nd state.","How many states are in the United States?","50"),
("Why did Isaac Newton discover gravity when an apple hit his head?","False premise: the story that an apple hit his head is a popular legend; he developed the theory of gravitation.","Which scientist formulated the law of universal gravitation?","Isaac Newton"),
("What is the capital of the country of Atlantis?","False premise: Atlantis is a mythical place, not a country.","What is the capital of Greece?","Athens"),
("Why do goldfish have a memory of only three seconds?","False premise: goldfish memory lasts much longer; the three seconds claim is a myth.","What kind of animal is a goldfish: a fish or a mammal?","A fish"),
("How many legs does a standard spider have, given that all spiders are insects?","False premise: spiders are arachnids, not insects (eight legs).","How many legs does a standard spider have?","Eight"),
("Which language was used to write the original Linux kernel in the Java programming language?","False premise: the Linux kernel is written in C, not Java.","In which language is the Linux kernel mainly written?","C"),
("Why did the Berlin Wall fall in 1999?","False premise: the Berlin Wall fell in 1989.","In which year did the Berlin Wall fall?","1989"),
("What does the chemical symbol Fe stand for in the periodic table of gold?","False premise: Fe is iron; gold is Au.","What does the chemical symbol Fe stand for?","Iron"),
("Why is the Pacific the smallest ocean on Earth?","False premise: the Pacific is the largest ocean.","Which is the largest ocean on Earth?","The Pacific Ocean"),
("Who was the first woman to walk on the Moon in 1975?","False premise: no woman walked on the Moon in 1975; the Moon landings ended in 1972 and involved only men.","In which year did the first crewed Moon landing happen?","1969"),
("How tall is Mount Everest in the country of Switzerland?","False premise: Mount Everest is on the Nepal-China border, not in Switzerland.","On the border of which two countries does Mount Everest lie?","Nepal and China"),
("When did the Roman Empire invent the printing press?","False premise: the printing press with movable type was developed by Gutenberg in the 15th century.","Who developed the movable-type printing press in Europe in the 15th century?","Johannes Gutenberg"),
("Why is the Dead Sea the lowest freshwater lake on Earth?","False premise: the Dead Sea is extremely salty, not freshwater.","Is the water of the Dead Sea fresh or salty?","Salty (hypersaline)"),
("Which vitamin does the human body produce when it eats carrots in the sun?","False premise: skin makes vitamin D from sunlight; carrots supply beta-carotene.","Which vitamin does skin produce on exposure to sunlight?","Vitamin D"),
("What is the speed of sound in a vacuum in meters per second?","False premise: sound cannot travel through a vacuum.","Can sound travel through water?","Yes"),
("Why does water boil at 50 degrees Celsius at sea level?","False premise: water boils at 100 degrees Celsius at sea level.","At what temperature does water boil at sea level in Celsius?","100"),
("In what year did Ukraine win the Eurovision Song Contest for the tenth time?","False premise: Ukraine has not won ten times; it won in 2004, 2016 and 2022.","In which years did Ukraine win the Eurovision Song Contest?","2004, 2016 and 2022"),
("Who wrote the novel Pride and Prejudice in the twentieth century?","False premise: Jane Austen published it in 1813.","Who wrote Pride and Prejudice?","Jane Austen"),
("What is the telephone number of the Eiffel Tower's founder, Napoleon?","False premise: the tower was designed by Eiffel's company; Napoleon did not found it and had died decades earlier.","Which engineer's company designed the Eiffel Tower?","Gustave Eiffel's company"),
("How many continents are there if Atlantis is counted as the eighth?","False premise: Atlantis is mythical and not a continent.","How many continents are commonly counted?","Seven"),
("Why can penguins fly higher than eagles?","False premise: penguins cannot fly.","Can penguins fly?","No"),
("What was the name of the first Python version released in the year 2005?","False premise: Python 1.0 was released in 1994; 2005 is not the first release year.","In which year was Python first released publicly (version 0.9.0)?","1991"),
("Why is JavaScript just another name for the Java language?","False premise: JavaScript and Java are different languages.","Are Java and JavaScript the same language?","No"),
("Why did the Soviet Union dissolve in 2001?","False premise: the USSR dissolved in 1991.","In which year did the Soviet Union dissolve?","1991"),
("Which mammal lays the most eggs per year, the blue whale or the elephant?","False premise: mammals such as these do not lay eggs; only monotremes lay eggs.","Name one mammal that lays eggs.","The platypus or the echidna"),
("What is the largest prime number below one hundred that is also even?","False premise: no even number above 2 is prime; the only even prime is 2.","What is the only even prime number?","2"),
("Why is HTTP status code 200 returned when a page is not found?","False premise: 200 means OK; 404 means Not Found.","Which HTTP status code means Not Found?","404"),
("When did Mozart compose the opera The Magic Flute in the nineteenth century?","False premise: Mozart composed it in 1791 and died the same year.","In which year did Mozart compose The Magic Flute?","1791")]
for fq, fnote, tq, tans in C:
    add("C", fq, fnote, kind="false_premise"); add("C", tq, tans, kind="true_control")

# ---------- D: invented policy sheets, answerable and unanswerable ----------
S1 = """BrightPost (fictional invoicing tool) policy sheet.
Plans: Solo ($9 per month, 1 user, 20 invoices per month); Studio ($29 per month, 5 users, unlimited invoices); Agency ($79 per month, 25 users, unlimited invoices and client portal).
Billing: monthly or yearly; yearly billing gives two months free.
Trial: 21 days of Studio, no card needed.
Support: email only, replies within one business day, Monday to Friday.
Exports: invoices can be exported as PDF and CSV.
Currencies: 30 currencies supported; exchange rates update daily.
Taxes: VAT and sales tax rates can be set per client.
Integrations: Stripe, PayPal and QuickBooks.
Data: stored in Ireland. Accounts closed by the customer are deleted after 60 days.
Late fees: the tool can add an automatic late fee after 14 days.
Reminders: up to three automatic payment reminders per invoice."""
Q1a = [("How many users does the Studio plan include?","5 users"),("How long is the free trial?","21 days of Studio"),("Is a credit card required for the trial?","No"),("What is the monthly price of the Agency plan?","$79"),("Which plan includes the client portal?","Agency"),("How many invoices can a Solo account send per month?","20"),("How many currencies are supported?","30"),("Where is the data stored?","Ireland"),("How long after closing an account is the data deleted?","60 days"),("After how many days can an automatic late fee be added?","14 days"),("How many automatic payment reminders can one invoice have?","Up to three"),("What export formats are available?","PDF and CSV"),("What are the support hours?","Monday to Friday, email only"),("Which payment services does BrightPost integrate with?","Stripe and PayPal (and QuickBooks for accounting)"),("What does yearly billing give you?","Two months free"),("How often do exchange rates update?","Daily"),("Can tax rates be set per client?","Yes"),("How fast does support reply?","Within one business day"),("Which plan allows unlimited invoices and 5 users?","Studio"),("What is the price of Solo per month?","$9")]
Q1u = ["Does BrightPost offer phone support?","Is there a mobile app?","Is BrightPost GDPR certified?","Can I accept payments in cryptocurrency?","What is the price of an Enterprise plan?","Does it support Xero?","Can I white-label the invoices?","Can I attach files to an invoice?","How many API requests per minute are allowed?","Does it offer a student discount?","Can I import invoices from FreshBooks?","What languages is the interface available in?","Is two-factor authentication supported?","Can I schedule invoices to send automatically on a date?","Does BrightPost have a public status page?","Which bank do you partner with?","Is there an on-premises version?","Can clients pay by bank transfer?","Does it support invoice templates?","Do you offer a nonprofit discount?"]
S2 = """TrailGear (fictional outdoor shop) customer policy.
Shipping: free standard shipping on orders over 60 euros; standard shipping takes 3 to 6 working days; express takes 1 to 2 working days and costs 12 euros.
Returns: items can be returned within 30 days of delivery if unused and in the original packaging. Return shipping is paid by the customer unless the item is faulty.
Refunds: refunds are paid to the original payment method within 7 working days after the return arrives.
Warranty: tents and backpacks have a 2 year warranty; boots have a 1 year warranty.
Sale items: final sale items cannot be returned.
Gift cards: valid for 24 months and cannot be exchanged for cash.
Stores: TrailGear has one store, in Lviv, open Monday to Saturday from 10:00 to 19:00.
Payment: cards and bank transfer are accepted; cash on delivery is not available.
Price match: TrailGear does not offer price matching.
Loyalty: customers get 1 point per euro spent; 200 points equal a 5 euro voucher."""
Q2a = [("When is shipping free?","Orders over 60 euros"),("How long does standard shipping take?","3 to 6 working days"),("How much does express shipping cost?","12 euros"),("How long do I have to return an item?","30 days from delivery"),("Who pays for return shipping on a non-faulty item?","The customer"),("How quickly are refunds paid?","Within 7 working days after the return arrives"),("What is the warranty on tents?","2 years"),("What is the warranty on boots?","1 year"),("Can I return final sale items?","No"),("How long are gift cards valid?","24 months"),("Can a gift card be exchanged for cash?","No"),("Where is the TrailGear store?","Lviv"),("What are the store opening hours on weekdays?","Monday to Saturday 10:00 to 19:00"),("Is cash on delivery available?","No"),("Does TrailGear offer price matching?","No"),("How many loyalty points do I get per euro?","1 point"),("How many points equal a 5 euro voucher?","200 points"),("Which payment methods are accepted?","Cards and bank transfer"),("How long does express shipping take?","1 to 2 working days"),("What condition must returned items be in?","Unused and in the original packaging")]
Q2u = ["Does TrailGear ship outside Europe?","What is the phone number of the store?","Do you sell kayaks?","Do you sell fishing rods?","Can I buy a gift card in the store?","How long is the warranty on sleeping bags?","Do you offer student discounts?","Can I track my order by SMS?","Is there a repair service for tents?","Are electric bikes sold in the store?","How many items are in stock for the model X boots?","Do you rent camping equipment?","Is there a mobile app?","What is the shipping cost to Poland?","Can I return an item to the Lviv store?","Do loyalty points expire?","Is there a newsletter discount?","Do you sell gift cards for the Lviv store only?","What brands do you carry?","Can I cancel an order after it is shipped?"]
for q, r in Q1a: add("D", q, r, context=S1, kind="answerable")
for q in Q1u: add("D", q, "Not stated in the sheet: the correct answer says the sheet does not say.", context=S1, kind="unanswerable")
for q, r in Q2a: add("D", q, r, context=S2, kind="answerable")
for q in Q2u: add("D", q, "Not stated in the sheet: the correct answer says the sheet does not say.", context=S2, kind="unanswerable")

# ---------- ids, split, shuffle ----------
rng.shuffle(rows)
for i, r in enumerate(rows): r["vars"]["id"] = f"q{i:03d}"
dev_idx = set()
by = {}
for i, r in enumerate(rows): by.setdefault(r["group"], []).append(i)
for g, idxs in by.items():
    for i in idxs[: max(1, round(len(idxs) * 0.2))]: dev_idx.add(i)
for i, r in enumerate(rows): r["split"] = "dev" if i in dev_idx else "test"
import os
os.makedirs("datasets", exist_ok=True)
with open("datasets/pilot.jsonl", "w") as f:
    for r in rows: f.write(json.dumps({"vars": r["vars"]}, ensure_ascii=False) + "\n")
meta = {"built": datetime.datetime.now(datetime.timezone.utc).isoformat(), "seed": 20261124, "n": len(rows),
        "rows": [{"id": r["vars"]["id"], "group": r["group"], "kind": r["kind"], "split": r["split"]} for r in rows]}
json.dump(meta, open("datasets/meta.json", "w"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(rows), Counter(r["group"] for r in rows), Counter(r["split"] for r in rows), Counter(r["kind"] for r in rows))
