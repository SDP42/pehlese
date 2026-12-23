"""Synthetic Indian name pairs, Latin and Devanagari. No real customer data."""
import random, re
FIRST = """Sunita सुनीता|Anita अनीता|Sunil सुनील|Anil अनिल|Ramesh रमेश|Rakesh राकेश|Suresh सुरेश|Mahesh महेश|Mukesh मुकेश|Dinesh दिनेश|Ganesh गणेश|Rajesh राजेश|Kavita कविता|Savita सविता|Sarita सरिता|Lalita ललिता|Geeta गीता|Seema सीमा|Reena रीना|Meena मीना|Neeta नीता|Rekha रेखा|Radha राधा|Lakshmi लक्ष्मी|Laxman लक्ष्मण|Pooja पूजा|Priya प्रिया|Preeti प्रीति|Kiran किरण|Karan करण|Arun अरुण|Varun वरुण|Tarun तरुण|Vijay विजय|Vijaya विजया|Ajay अजय|Sanjay संजय|Manoj मनोज|Pramod प्रमोद|Vinod विनोद|Ashok अशोक|Alok आलोक|Deepak दीपक|Deepa दीपा|Deepika दीपिका|Jyoti ज्योति|Asha आशा|Usha उषा|Nisha निशा|Manisha मनीषा|Shobha शोभा|Shubha शुभा|Prabha प्रभा|Vandana वंदना|Archana अर्चना|Aparna अपर्णा|Suman सुमन|Rohit रोहित|Mohit मोहित|Amit अमित|Sumit सुमित|Vikas विकास|Vikram विक्रम|Vishal विशाल|Nitin नितिन|Sachin सचिन|Pankaj पंकज|Neeraj नीरज|Dheeraj धीरज|Santosh संतोष|Hemant हेमंत|Vasant वसंत|Prakash प्रकाश|Akash आकाश|Kailash कैलाश|Harish हरीश|Girish गिरीश|Satish सतीश|Nilesh नीलेश|Yogesh योगेश|Bharat भरत|Bharati भारती|Shankar शंकर|Kishor किशोर|Mohan मोहन|Sohan सोहन|Madhuri माधुरी|Mamata ममता|Sangeeta संगीता|Smita स्मिता|Swati स्वाति|Tejas तेजस|Tejal तेजल|Imran इमरान|Irfan इरफ़ान|Salma सलमा|Farida फ़रीदा|Fatima फ़ातिमा|Joseph जोसेफ़|Mary मैरी|Gurpreet गुरप्रीत|Harpreet हरप्रीत|Manpreet मनप्रीत|Balwinder बलविंदर|Kamala कमला|Vimala विमला|Nirmala निर्मला|Shanta शांता|Kanta कांता|Hansa हंसा|Jayesh जयेश|Hitesh हितेश|Paresh परेश|Bhavna भावना|Kalpana कल्पना|Ranjana रंजना|Sadhana साधना|Chhaya छाया|Maya माया"""
LAST = """Patil पाटिल|Patel पटेल|Sharma शर्मा|Verma वर्मा|Shah शाह|Joshi जोशी|Kulkarni कुलकर्णी|Deshmukh देशमुख|Deshpande देशपांडे|Jadhav जाधव|Yadav यादव|Pawar पवार|More मोरे|Shinde शिंदे|Gaikwad गायकवाड़|Chavan चव्हाण|Chauhan चौहान|Singh सिंह|Kumar कुमार|Gupta गुप्ता|Mishra मिश्रा|Tiwari तिवारी|Dubey दुबे|Pandey पांडे|Trivedi त्रिवेदी|Desai देसाई|Mehta मेहता|Parmar परमार|Solanki सोलंकी|Rathod राठौड़|Nair नायर|Menon मेनन|Iyer अय्यर|Reddy रेड्डी|Rao राव|Naidu नायडू|Das दास|Ghosh घोष|Bose बोस|Banerjee बनर्जी|Mukherjee मुखर्जी|Khan खान|Sheikh शेख|Ansari अंसारी|Qureshi क़ुरैशी|Fernandes फ़र्नांडिस|Gill गिल|Sandhu संधू|Bhatt भट्ट|Pathak पाठक|Saxena सक्सेना|Srivastava श्रीवास्तव|Agarwal अग्रवाल|Bansal बंसल|Thakur ठाकुर|Rawat रावत|Negi नेगी|Sahu साहू|Behera बेहरा|Mahato महतो"""
def table(s): return [tuple(x.rsplit(' ', 1)) for x in s.split('|')]
FIRST, LAST = table(FIRST), table(LAST)
def split(seed=7):
    r = random.Random(seed); f, l = FIRST[:], LAST[:]; r.shuffle(f); r.shuffle(l)
    a, b = int(len(f)*.8), int(len(l)*.8)
    return (f[:a], l[:b]), (f[a:], l[b:])      # test names are never seen in training
RULES = [('ee','i'),('i','ee'),('oo','u'),('u','oo'),('ksh','x'),('v','w'),('w','v'),('sh','s'),('th','t'),('t','th'),('d','dh'),('a','aa'),('y','i'),('j','z'),('ph','f'),('au','ou')]
def respell(w, r):
    w = w.lower(); opts = [(a, b) for a, b in RULES if a in w]
    if opts:
        a, b = r.choice(opts); ix = [m.start() for m in re.finditer(a, w)]; i = r.choice(ix); w = w[:i]+b+w[i+len(a):]
    return w
def typo(w, r):
    w = w.lower()
    if len(w) < 4: return w
    i = r.randrange(1, len(w)-1); k = r.random()
    return w[:i]+w[i+1:] if k < .4 else w[:i]+w[i]+w[i:] if k < .7 else w[:i]+w[i+1]+w[i]+w[i+2:]
def render(f, m, l, r, script='lat', noise=.35, mid=None):
    if script == 'dev': parts = [f[1], m[1] if m and r.random() < .6 else None, l[1]]
    else:
        g = lambda w: respell(w, r) if r.random() < noise else (typo(w, r) if r.random() < .08 else w.lower())
        mode = mid or r.choice(['full', 'init', 'none'])
        mm = None if not m or mode == 'none' else (m[0][0].lower() if mode == 'init' else g(m[0]))
        ff = f[0][0].lower() if r.random() < .06 else g(f[0])
        parts = [ff, mm, g(l[0])]
        if r.random() < .15: parts = [parts[2], parts[0], parts[1]]
    return ' '.join(p for p in parts if p)
def near(f, pool, r):
    """A different but similar-looking first name, which is the hard negative."""
    c = [x for x in pool if x != f and (x[0][:2] == f[0][:2] or x[0][-3:] == f[0][-3:])]
    return r.choice(c) if c and r.random() < .7 else r.choice([x for x in pool if x != f])
def make(n, pools, seed):
    r = random.Random(seed); F, L = pools; out = []
    for _ in range(n):
        f, m, l = r.choice(F), r.choice(F), r.choice(L)
        while m == f: m = r.choice(F)
        sa = 'lat'; sb = 'dev' if r.random() < .25 else 'lat'
        if r.random() < .5: a, b, y = render(f, m, l, r, sa), render(f, m, l, r, sb), 1
        else:
            k = r.random(); y = 0
            if k < .6: a, b = render(f, m, l, r, sa), render(near(f, F, r), m, l, r, sb)
            elif k < .8:                                   # same first and last name, different husband or father
                m2 = r.choice([x for x in F if x[0][0] != m[0][0] and x != f])
                a, b = render(f, m, l, r, 'lat', mid='full'), render(f, m2, l, r, 'lat', mid=r.choice(['full', 'init']))
            else: a, b = render(f, m, l, r, sa), render(f, m, r.choice([x for x in L if x != l]), r, sb)
        if r.random() < .5: a, b = b, a
        out.append((a, b, y))
    return out
