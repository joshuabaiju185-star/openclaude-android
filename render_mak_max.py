from PIL import Image, ImageDraw, ImageFont
import os, subprocess, textwrap, glob

W, H = 1080, 1920
FPS = 24
OUT = "mak_max_ai_video.mp4"
WORK = "/tmp/mak_max_render"
os.makedirs(WORK, exist_ok=True)

font_bold = "/usr/share/fonts/opentype/malayalam/Gayathri-Regular.otf"
font_regular = "/usr/share/fonts/opentype/malayalam/Manjari-Regular.otf"
try:
    fb = ImageFont.truetype(font_bold, 74)
    fr = ImageFont.truetype(font_regular, 40)
except OSError:
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 74)
    fr = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)

scenes = [
    ("എന്റെ നാട്ടിൽ,\nഓരോ നായക്കും ജീവിതത്തിൽ\nഒരേയൊരു വാചകം മാത്രമേയുള്ളൂ.", "intro"),
    ("അതിന് ശേഷം,\nആ വാചകം ഇനി ഒരിക്കലും പറയാൻ\nസാധിക്കില്ല.", "silence"),
    ("ചില നായ്ക്കൾ\nഅത് അവസാനത്തിനായി\nസൂക്ഷിച്ചുവെക്കും.", "framed"),
    ("ചിലർ അത്\nഇടയ്ക്ക് പാഴാക്കിക്കളയും.", "palm"),
    ("ഒരു അയൽക്കാരന്റെ പൂഡിന്റെ വാചകം\nവഴിയിലൂടെ കടന്നിരുന്ന മനുഷ്യനെ\nകുരച്ചുകൊണ്ട് കൊടുത്തു.", "dog"),
    ("“ആ മനുഷ്യൻ ദുഷ്ടനാണ്.”", "house"),
    ("അങ്കിളിന്റെ നായ\nക്രിസ്മസ് സന്തോഷത്തിന്റെ\nമേശയിലേക്ക് നോക്കി പറഞ്ഞു,\n“ബേക്കൺ.”", "table"),
    ("കുടുംബങ്ങൾ\nആ വാചകം ഫ്രെയിം ചെയ്ത്\nസ്വീകരണമുറിയിൽ തൂക്കുമായിരുന്നു.", "frames"),
    ("അമ്മൂമ്മയുടെ വീട്ടിൽ ഒരു ഫ്രെയിമുണ്ട്.\n“എന്നെ തിരഞ്ഞെടുത്തതിന് നന്ദി.”", "grandma"),
    ("എന്റെ നായയുടെ പേര് മാക്സ്.\nഅവന് 13 വയസ്സായി,\nഞാൻ അവന്റെ പ്രായം.", "max"),
    ("ഇതുവരെ ഒരു വാക്കും\nഅവൻ പറഞ്ഞിട്ടില്ല.", "quiet"),
    ("സ്കൂൾ കുട്ടികൾ പറയും,\n“അവന് നിന്നെ സ്നേഹമില്ല.”", "school"),
    ("എന്റെ ഓരോ രാത്രിയും\nഅവന്റെ അരികിൽ ഞാൻ കെഞ്ചും.", "bed"),
    ("“പറയൂ മാക്സ്.\nഎന്നെ സ്നേഹിക്കുന്നു എന്ന്\nഒന്ന് പറയൂ.”", "whisper"),
    ("അവൻ എന്റെ മുഖത്ത്\nനക്കി മാത്രം.", "lick"),
    ("ഈ വർഷം\nമാക്സിന് പടികൾ കയറാൻ\nകഴിയാതായി.", "stairs"),
    ("ഞാൻ അവനെ എടുത്തുകൊണ്ടു പോയി.\nപിന്നെ അവൻ ഭക്ഷണം നിർത്തി.", "carry"),
    ("മൃഗഡോക്ടർ പറഞ്ഞു,\n“ഇനി കുറച്ചു ദിവസങ്ങൾ മാത്രം.”", "doctor"),
    ("“ഒന്നും പറയാതെ\nനീ പോകാൻ പോകുകയാണോ?”", "anger"),
    ("അവൻ എന്നെ നോക്കി\nവാലാട്ടി.", "tail"),
    ("അവന്റെ അവസാന രാത്രിയിൽ,\nഅവൻ പുതപ്പിൽ കിടന്നു.", "blanket"),
    ("“മാക്സ്, ദയവായി.\nഎന്തെങ്കിലും?”\nഅവൻ വായ തുറന്നു.\nപക്ഷേ… ഒന്നുമില്ല.", "mouth"),
    ("“എന്തുകൊണ്ടാണ്\nനീ എന്നോട് ഒരിക്കലും\nസംസാരിക്കാത്തത്?”", "cry"),
    ("അമ്മ ഞങ്ങളോടൊപ്പം\nതറയിൽ ഇരുന്നു.", "mom"),
    ("അവൻ ഒരു വാചകം\nഇതിനകം തന്നെ പറഞ്ഞിട്ടുണ്ട്,\nഎന്ന് അമ്മ പറഞ്ഞു.", "reveal"),
    ("എട്ടുമാസം പ്രായത്തിൽ,\nഅവൻ എന്റെ മുഴങ്ങൻ ശ്വാസം\nമുഴുവനായി ശ്രദ്ധിച്ചു.", "baby"),
    ("ഒരു രാത്രി\nമാക്സ് മാതാപിതാക്കളുടെ മുറിയിലേക്ക്\nഓടിക്കയറി അലറി.", "run"),
    ("“കുഞ്ഞ് ശ്വസിക്കുന്നില്ല.”", "save"),
    ("എന്റെ അച്ഛൻ\nകൃത്യസമയത്ത്\nഎന്റെ അടുത്തെത്തി.", "dawn"),
    ("എനിക്ക് സംസാരിക്കാൻ കഴിയുന്നതിനു മുമ്പ്,\nഅവൻ തന്റെ ജീവന്റെ\nഏകവാചകം എന്റെ ജീവിതത്തിനായി\nസമർപ്പിച്ചു.", "word"),
    ("ഞങ്ങൾ ആ വാചകം\nഫ്രെയിമാക്കിയില്ല.\nഓർക്കാൻ ഭയമായിരുന്നു.", "frame"),
    ("13 വർഷം,\nഅവന് എന്നോട് സ്നേഹമില്ലെന്ന്\nഞാൻ കരുതി.", "years"),
    ("അവൻ എപ്പോഴും\nഅവിടെത്തന്നെയുണ്ടായിരുന്നു.", "always"),
    ("പറയാൻ ഒന്നും ബാക്കിയില്ലാതെ,\nകാരണം അവൻ\nഎല്ലാം ഇതിനകം പറഞ്ഞിട്ടുണ്ടായിരുന്നു.", "complete"),
    ("ആ രാത്രിയിൽ\nഞാൻ അവനുവേണ്ടി സംസാരിച്ചു.", "night"),
    ("“എനിക്ക് നിന്നെ ഇഷ്ടമാണ്,\nമാക്സ്.”", "love"),
    ("അവന് പറയാൻ കഴിയാതിരുന്ന\nഓരോ തവണയ്ക്കും,\nഞാൻ അത് നൂറുതവണ പറഞ്ഞു.", "repeat"),
    ("അവന്റെ തല എന്റെ കൈയിൽ വെച്ച്\nഅവൻ ഉറങ്ങി.", "sleep"),
    ("പകൽ വരെ\nഅവൻ ഉണർന്നില്ല.", "morning"),
    ("ഇപ്പോൾ നമ്മുടെ സ്വീകരണമുറിയിൽ\nഒരു ഫ്രെയിം ഉണ്ട്.", "room"),
    ("അത് പറയുന്നു:\n“കുഞ്ഞ് ശ്വസിക്കുന്നില്ല.”", "final"),
    ("ഇതുവരെ ഞാൻ വായിച്ചതിൽ\nഏറ്റവും മനോഹരമായ വാചകം.", "ending"),
]

palette = [
    ("#12372A", "#E8C86A"), ("#0E2B24", "#D9B75D"), ("#1F4A3B", "#F2D58A"),
]

def wrap(text, font, width):
    lines = []
    for para in text.split("\n"):
        if not para:
            lines.append("")
            continue
        words = para.split(" ")
        line = ""
        for word in words:
            test = line + (" " if line else "") + word
            if ImageDraw.Draw(Image.new("RGB",(1,1))).textbbox((0,0), test, font=font)[2] <= width:
                line = test
            else:
                if line: lines.append(line)
                line = word
        if line: lines.append(line)
    return lines

def draw_scene(text, idx, tag):
    bg, accent = palette[idx % len(palette)]
    im = Image.new("RGB", (W,H), bg)
    d = ImageDraw.Draw(im)
    # warm Kerala sunlight
    d.rectangle((0,0,W,210), fill="#173F32")
    d.ellipse((790,-180,1250,260), fill="#DDAA4E")
    d.rectangle((0,1450,W,H), fill="#0A201A")
    # blocky palms
    d.rectangle((95,610,150,1520), fill="#6B4B32")
    d.polygon([(120,700),(20,570),(140,650),(240,530),(150,690),(330,610),(135,735)], fill="#1B5A43")
    d.rectangle((900,720,950,1500), fill="#6B4B32")
    d.polygon([(925,820),(800,680),(915,790),(1030,650),(940,820),(1100,760),(930,850)], fill="#1B5A43")
    # Kerala red-tile house / veranda
    d.rectangle((280,1120,820,1450), fill="#A55C42")
    d.polygon([(235,1120),(550,870),(865,1120)], fill="#C77952")
    d.polygon([(235,1120),(865,1120),(820,1170),(280,1170)], fill="#713E32")
    d.rectangle((430,1210,670,1450), fill="#6D3F31")
    d.rectangle((470,1250,630,1450), fill="#201E1A")
    d.rectangle((300,1180,400,1450), fill="#8B4A38")
    d.rectangle((700,1180,800,1450), fill="#8B4A38")
    # dog silhouette
    d.ellipse((540,1280,710,1410), fill="#241F1A")
    d.ellipse((650,1320,760,1390), fill="#241F1A")
    d.ellipse((690,1295,800,1370), fill="#241F1A")
    d.polygon([(690,1310),(730,1240),(760,1310)], fill="#241F1A")
    d.rectangle((570,1390,610,1510), fill="#241F1A")
    d.rectangle((680,1390,720,1510), fill="#241F1A")
    d.ellipse((710,1340,830,1370), fill="#241F1A")
    d.arc((795,1330,860,1390), 270,90, fill="#E8C86A", width=10)

    # frame and title area
    d.rectangle((70,290,1010,1080), outline="#F2D58A", width=12)
    d.rectangle((92,312,988,1058), outline="#0A201A", width=5)
    lines = wrap(text, fb, 820)
    height = sum(fb.getbbox(line)[3]-fb.getbbox(line)[1] for line in lines if line) + (len(lines)-1)*16
    y = 430 if height < 500 else 350
    for line in lines:
        if not line: y += 16; continue
        bbox = d.textbbox((0,0), line, font=fb)
        tw = bbox[2]-bbox[0]
        d.text(((W-tw)//2+5, y+7), line, font=fb, fill="#061713")
        d.text(((W-tw)//2, y), line, font=fb, fill="#FFF4C9")
        y += bbox[3]-bbox[1] + 16
    d.text((100,170), f"{idx+1:02d}", font=fr, fill="#F2D58A")
    im.save(f"{WORK}/scene_{idx:03d}.png")

audio_files = []
for i,(text,tag) in enumerate(scenes):
    draw_scene(text,i,tag)
    clean = text.replace("\n"," ").replace("…","")
    mp3 = f"{WORK}/voice_{i:03d}.mp3"
    wav = f"{WORK}/voice_{i:03d}.wav"
    subprocess.run(["espeak-ng","-v","ml","-s","150","-p","40","-w",wav,clean],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    audio_files.append(wav)

# Create 42 segments of 7 seconds, fitting the 294-second target.
duration = 294
per = duration / len(scenes)
clips=[]
for i,wav in enumerate(audio_files):
    png=f"{WORK}/scene_{i:03d}.png"
    mp4=f"{WORK}/clip_{i:03d}.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-loop","1","-i",png,
                     "-i",wav,"-t",str(per),
                     "-vf",f"scale={W}:{H},zoompan=z='min(zoom+0.00035,1.08)':d={int(per*FPS)}:s={W}x{H}:fps={FPS}",
                     "-af",f"apad=whole_dur={per}",
                     "-c:v","libx264","-tune","stillimage","-pix_fmt","yuv420p","-r",str(FPS),
                     "-c:a","aac","-b:a","128k",mp4])
    clips.append(mp4)

with open(f"{WORK}/clips.txt","w") as f:
    for clip in clips:
        f.write(f"file '{clip}'\n")
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",
                f"{WORK}/clips.txt","-c","copy",OUT])
print(OUT)
