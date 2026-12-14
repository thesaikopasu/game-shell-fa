<div dir="rtl">

# گیم‌شل فارسی (GameShell-fa) — بازی‌ای برای یادگیری شل یونیکس

![تصویر الهام‌گرفته از بازی](Images/illustration-small.png)

نسخه‌ی فارسی پروژه‌ی آزاد [GameShell](https://github.com/phyver/GameShell) با زبان `fa`.
یاد دادن کار با شل یونیکس به دانشجویان سال اول دانشگاه یا دانش‌آموزان همیشه راحت و سرگرم‌کننده نیست.
گیم‌شل در دانشگاه ساووا مون بلان فرانسه ساخته شد تا دانشجوها با یک شل *واقعی* کار کنند،
به‌شیوه‌ای که تشویق‌کننده‌ی یادگیری باشه و هم‌زمان سرگرم‌کننده هم باشه.

ایده‌ی اولیه، متعلق به رودالف لپیگر، این بود که یک نشست استاندارد `bash`
با یک فایل پیکربندی مناسب اجرا بشه که «مأموریت»هایی رو تعریف کنه و این مأموریت‌ها
برای پیشرفت در بازی «بررسی» بشن.

نتیجه رو ببینید...

![اولین مأموریت گیم‌شل](Images/gameshell_first_mission_small.gif)

گیم‌شل به انگلیسی، فرانسوی، ایتالیایی و **فارسی** موجوده.

لحن ترجمه‌ی فارسی غیررسمی و با «تو» ــه؛ دستورها و متغیرهای شل (`cd`، `ls`، `gsh check`، `$GSH_HOME/...`)
انگلیسی باقی ماندن — فقط متن‌ها و اسم‌های داخل دنیای بازی ترجمه شدن.
اسم پوشه‌ها و فایل‌های روی دیسک عمداً انگلیسیِ اصلی می‌مونن (`Castle`، `Forest/Hut/Chest`، `coin`، `journal.txt` و…) و کلمه‌های فارسی فقط در متن هدف‌ها و راهنما میان.

</div>

<div dir="ltr">

Feel free to send us your remarks, questions or suggestions by opening
[issues](https://github.com/thesaikopasu/game-shell-fa/issues) or submitting
[pull requests](https://github.com/thesaikopasu/game-shell-fa/pulls).
We are particularly interested in any new missions you might create!

</div>

<div dir="rtl">

## شروع سریع

گیم‌شل باید روی هر سیستم استاندارد لینوکسی کار کنه و روی macOS و BSD هم (با تست کمتر) کار می‌کنه.
روی Debian یا Ubuntu، تنها وابستگی‌ها (به‌جز `bash`) بسته‌های `gettext-base` و `awk` هستن (دومی معمولاً پیش‌فرض نصب شده).
بعضی مأموریت‌ها وابستگی‌های بیشتری دارن: اگر وابستگی‌ها فراهم نباشن، اون مأموریت‌ها رد می‌شن.
روی Debian یا Ubuntu برای نصب همه‌ی وابستگی‌های بازی و مأموریت‌ها این دستور رو اجرا کنید:

</div>

```sh
$ sudo apt install gettext man-db procps psmisc nano tree ncal x11-apps
```

<div dir="rtl">

برای بقیه‌ی سیستم‌ها (macOS، BSD و...) به [راهنمای کاربر](doc/user_manual.md) نگاه کنید.

مطمئنید همه‌ی وابستگی‌ها نصب شدن؟ آخرین نسخه‌ی بازی رو با این دو دستور امتحان کنید:

</div>

```sh
$ wget https://github.com/thesaikopasu/game-shell-fa/releases/download/latest/gameshell-fa.sh
$ bash gameshell-fa.sh
```

<div dir="rtl">

دستور اول آخرین نسخه‌ی بازی رو به‌صورت یک آرشیو خوداستخراج‌شونده دانلود می‌کنه و دومی بازی رو از اون آرشیو راه‌اندازی و اجرا می‌کنه.
دستورهای بازی مستقیم داخل خود بازی توضیح داده شدن.

اگه از اجرای اسکریپت‌های ناشناس روی کامپیوترتون راحت نیستید، می‌تونید از سورس بازی رو اجرا کنید:

</div>

```sh
$ git clone https://github.com/thesaikopasu/game-shell-fa.git
$ cd game-shell-fa
$ bash start.sh -L fa
```

<div dir="rtl">

با `-L fa` بازی فارسی اجرا می‌شه؛ با `-L en` می‌تونید به انگلیسی برگردید (زبان‌های `fr` و `it` هم موجودن).

وقتی بازی رو تموم کنید (با `control-d` یا دستور `gsh exit`) پیشرفتتون توی یک فایل جدید ذخیره می‌شه (به اسم `gameshell-save.sh` در حالت پیش‌فرض).
با اجرای اون فایل می‌تونید بازی رو از همون‌جا ادامه بدید. زبان بازی توی فایل ذخیره قفل می‌شه تا دنیای بازی دوزبانه و به‌هم‌ریخته نشه (#100 و #190).

### داکر

</div>

```sh
$ docker build -t gsh-fa .
$ docker run -it gsh-fa
```

<div dir="rtl">

توجه: وقتی از داکر بازی می‌کنید پیشرفتتون ذخیره نمی‌شه، و برای اجرای برنامه‌های X از داخل گیم‌شل فلگ‌های بیشتری لازمه.
به [این بخش](doc/deps.md#running-GameShell-from-a-docker-container) راهنمای کاربر مراجعه کنید.

### GitHub Codespaces (یا VSCode)

</div>

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/thesaikopasu/game-shell-fa)

<div dir="rtl">

این ریپو برای افزونه‌ی Visual Studio Code
[Dev Container](https://containers.dev/) پیکربندی شده و می‌تونه از طریق
[Github Codespaces](https://github.com/features/codespaces) هم اجرا بشه.

وقتی Codespace بالا اومد، بازی رو با این دستور از ترمینال اجرا کنید:

</div>

```sh
bash start.sh -L fa
```

<div dir="rtl">

گزینه‌ی `-L` زبان دیگه‌ای رو انتخاب می‌کنه.
برای تجربه‌ی مشابه روی ماشین خودتون بدون محدودیت و هزینه‌ی Codespaces به [مستندات Dev Container](https://containers.dev/supporting#tools) مراجعه کنید.

## مستندات

برای اطلاعات بیشتر درباره‌ی گیم‌شل به این اسناد مراجعه کنید:

- [راهنمای کاربر](doc/user_manual.md) — اطلاعات اجرای بازی روی همه‌ی پلتفرم‌های پشتیبانی‌شده (لینوکس، macOS، BSD)، اجرای بازی از روی سورس، ساخت آرشیو سفارشی بازی (که برای تدریس در کلاس مفیده) و موارد دیگه.
- [راهنمای توسعه‌دهنده](doc/dev_manual.md) — اطلاعات ساخت مأموریت جدید، ترجمه‌ی مأموریت‌ها و مشارکت در توسعه‌ی بازی.
- [تغییرات این نسخه‌ی فارسی](CHANGELOG.md) — چه کارهایی برای ترجمه و رفع باگ‌های نسخه‌ی فارسی انجام شد.
- [ابزارهای فارسی](tools/fa/README.md) — مولد `fa.po` مأموریت‌ها و جدول ترجمه‌های فارسی.

نسخه‌های دیگه‌ی README: [English](README-en.md) · [Français](README-fr.md) · [Italiano](README-it.md)
</div>

<div dir="ltr">

Who is developing GameShell?
----------------------------

### Developers

The game is currently being developed by:
* [Pierre Hyvernat](http://www.lama.univ-smb.fr/~hyvernat) (main developer,
  [pierre.hyvernat@univ-smb.fr](mailto:pierre.hyvernat@univ-smb.fr)),
* [Rodolphe Lepigre](https://lepigre.fr).

### Mission contributors

* Pierre Hyvernat
* Rodolphe Lepigre
* Christophe Raffalli
* Xavier Provencal
* Clovis Eberhart
* Sébastien Tavenas
* Tiemen Duvillard

### Translation

#### Persian Version

* GameShell-fa contributors (see `CHANGELOG.md` and `tools/fa/`)

#### Italian Version

* Daniele Scasciafratte (@mte90)
* Paolo Mauri (@maupao)
* Marco Ciampa (@ciampix)
* Antonio Vivace (@avivace)
* Lorenzo Millucci (@lmillucci)
* Sirio Negri (@ziriuz84)
* Domenico Mammola (@domenicomammola)
* Leonardo Canello (@anulo2)
* @michirod
* @serhack
* WhiteShield (@wshield05)
* @gioisco

### Special thanks

* All the students who found *many* bugs in the early versions.
* Joan Stark (a.k.a, jgs), who designed hundreds of ASCII-art pieces in the
  late 90s. Most of the ASCII-art encountered in GameShell are due to her.

</div>

<div dir="rtl">

مجوز
----

گیم‌شل تحت مجوز [GPLv3](https://www.gnu.org/licenses/gpl-3.0.en.html) منتشر شده — متن کاملش توی فایل [LICENSE](LICENSE) هست.

لطفاً اگر از گیم‌شل استفاده می‌کنید به این ریپو لینک بدید.
گیم‌شل آزاد و متن‌بازه و استفاده ازش مجانیه. یکی از راه‌های تشکر از کارش فرستادن یک کارت‌پستال واقعیه به:

</div>

```
  Pierre Hyvernat
  Laboratoire de Mathématiques, CNRS UMR 5127
  Université de Savoie
  73376 Le Bourget du Lac
  FRANCE
```
