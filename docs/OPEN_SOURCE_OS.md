# دليل أنظمة التشغيل مفتوحة المصدر

صور أنظمة التشغيل (ISO) تبلغ أحجامها غالبًا عدة غيغابايتات، وهي أكبر من حدود مستودعات GitHub ومن مساحة المكتبة على الحساب؛ لذلك **لا نرفع صور الأنظمة إلى المستودع**، بل نجمع شيفراتها المصدرية في قسم «أنظمة تشغيل مفتوحة» بالموقع، ونضع هنا روابط التحميل الرسمية والتوصيات العملية. بهذا يبقى حسابك مكتبة علمية، وتبقى الأنظمة تُحمَّل من مصادرها الموثوقة.

> قاعدة ذهبية: حمّل دائمًا من الموقع الرسمي، وتحقّق من بصمة SHA-256 أو التوقيع الرقمي، وجرّب النظام الجديد على جهاز افتراضي أو ذاكرة مؤقتة قبل تثبيته على جهازك.

## حسب حاجتك

### ١. للمبتدئ الذي يريد سطح مكتب هادئًا

| النظام | لماذا؟ | الترخيص | الموقع الرسمي |
| --- | --- | --- | --- |
| **Linux Mint** | واجهة شبيهة بويندوز، مجتمع كبير، تحديثات مستقرة، مناسب للأجهزة القديمة | GPL ومكوّنات حرة | <https://linuxmint.com/> |
| **Ubuntu LTS** | أكثر توزيعة انتشارًا ودعمًا للعتاد، إصدارات طويلة الدعم | حرة (GPL ومتنوعة) | <https://ubuntu.com/download/desktop> |
| **Zorin OS** | واجهة عصرية سهلة لمن ينتقل من ويندوز | حرة بأجزاء تجارية اختيارية | <https://zorin.com/os/> |
| **Fedora Workstation** | تقنيات حديثة وتطوير نشط وتجربة سطح مكتب مصقولة | حرة (MIT/GPL ومتنوعة) | <https://fedoraproject.org/workstation/> |

### ٢. للخوادم والاستقرار طويل الأمد

| النظام | لماذا؟ | الترخيص | الموقع الرسمي |
| --- | --- | --- | --- |
| **Debian** | استقرار عالٍ ودورة إصدارات بطيئة ومجتمع عريق | حرة (DFSG) | <https://www.debian.org/> |
| **Ubuntu Server / LTS** | دعم تجاري اختياري وانتشار واسع في التوثيق | حرة | <https://ubuntu.com/download/server> |
| **Alpine Linux** | خفيف جدًا وآمن افتراضيًا وشائع في الحاويات | MIT/GPL ومتنوعة | <https://alpinelinux.org/> |
| **Rocky Linux** | بديل متوافق مع Red Hat Enterprise Linux | حرة | <https://rockylinux.org/> |

### ٣. للأمان والخصوصية

| النظام | الاستخدام المناسب | ملاحظات | الموقع الرسمي |
| --- | --- | --- | --- |
| **Tails** | تصفّح حساس يقلّل الآثار على القرص | يعمل من USB ويوجّه الاتصال عبر Tor | <https://tails.net/> |
| **Qubes OS** | عزل التطبيقات في أجهزة افتراضية منفصلة | يحتاج عتادًا جيدًا وفهمًا أعمق | <https://www.qubes-os.org/> |
| **OpenBSD** | خادم أو محطة عمل بأمان افتراضي قوي | توثيق ممتاز، عتاد محدود نسبيًا | <https://www.openbsd.org/> |
| **Kali Linux** | تعلّم الأمن السيبراني واختبار الاختراق المصرح به | ليس نظام استخدام يومي كبديل أول | <https://www.kali.org/> |
| **Parrot OS** | تعلّم الأمن والخصوصية بتوزيعة خفيفة | للاستخدام المصرح به والتعليم | <https://parrotsec.org/> |

### ٤. للتعلم وفهم النظم

| النظام | ما يميزه؟ | الموقع الرسمي |
| --- | --- | --- |
| **Arch Linux** | بناء نظامك خطوة بخطوة وفهم مكوناته | <https://archlinux.org/> |
| **Gentoo** | بناء الحزم من المصدر وتحكم دقيق | <https://www.gentoo.org/> |
| **NixOS** | تكوين قابل للتكرار وتراجع آمن | <https://nixos.org/> |
| **Haiku** | نظام خفيف مستوحى من BeOS | <https://www.haiku-os.org/> |
| **ReactOS** | محاولة نظام حر متوافق مع ويندوز | <https://reactos.org/> |
| **SerenityOS** | مشروع من الصفر: نواة وواجهة وتطبيقات | <https://serenityos.org/> |
| **FreeBSD / NetBSD / OpenBSD** | عائلة BSD الكلاسيكية للخوادم والأنظمة الشبكية | <https://www.freebsd.org/> · <https://www.netbsd.org/> · <https://www.openbsd.org/> |

### ٥. للأجهزة المدمجة والشبكات والهواتف

| النظام | الاستخدام | الموقع الرسمي |
| --- | --- | --- |
| **OpenWrt** | تحويل راوتر إلى لينكس مرن | <https://openwrt.org/> |
| **Alpine Linux** | حاويات وخدمات خفيفة | <https://alpinelinux.org/> |
| **postmarketOS** | لينكس على الهواتف المدعومة | <https://postmarketos.org/> |
| **LineageOS** | أندرويد حر للأجهزة المدعومة | <https://lineageos.org/> |
| **GrapheneOS** | أندرويد مع تعزيز خصوصية وأمان لهواتف مدعومة | <https://grapheneos.org/> |
| **CalyxOS** | أندرويد حر يركز على الخصوصية | <https://calyxos.org/> |
| **Raspberry Pi OS** | نظام لجهاز Raspberry Pi والتعلّم | <https://www.raspberrypi.com/software/> |

## شيفرات المصدر المختارة في المكتبة

| المشروع | الترخيص | المستودع |
| --- | --- | --- |
| Linux kernel | GPL-2.0 | <https://github.com/torvalds/linux> |
| FreeBSD src | BSD-2-Clause | <https://github.com/freebsd/freebsd-src> |
| NetBSD src | BSD | <https://github.com/NetBSD/src> |
| OpenBSD src | BSD/ISC | <https://github.com/openbsd/src> |
| Haiku | MIT | <https://github.com/haiku/haiku> |
| ReactOS | GPL-2.0 | <https://github.com/reactos/reactos> |
| SerenityOS | BSD-2-Clause | <https://github.com/SerenityOS/serenity> |
| NixOS nixpkgs | MIT | <https://github.com/NixOS/nixpkgs> |
| OpenWrt | GPL-2.0 | <https://github.com/openwrt/openwrt> |
| Archiso | GPL-3.0 | <https://github.com/archlinux/archiso> |
| Alpine aports | غير محدد تلقائيًا | <https://github.com/alpinelinux/aports> |
| Qubes core-admin | LGPL-2.1 | <https://github.com/QubesOS/qubes-core-admin> |

## لماذا لا توجد نسخ Fork لهذه الأنظمة في حسابك؟

مستودعات نواة لينكس وFreeBSD وSerenity وغيرها ضخمة جدًا (ملايين الأسطر وسنوات من التاريخ)، ونسخها إلى حساب شخصي لا يضيف قيمة عملية للاستخدام اليومي، وقد يثقل الحساب دون داعٍ. المختار في المكتبة هو **الفهرس والروابط الرسمية**، ومع ذلك تستطيع نسخ أي مستودع منها إلى حسابك بزر Fork من صفحته متى شئت.

## نصائح للانتقال الآمن

1. أنشئ نسخة احتياطية لملفاتك المهمة أولًا.
2. جرّب النظام في آلة افتراضية (VirtualBox أو virt-manager) أو على USB للاستعراض المباشر.
3. تحقق من مجموع التحقق المنشور على الموقع الرسمي لكل صورة قبل الكتابة على ذاكرة USB.
4. ابدأ بتوزيعة مستقرة للمبتدئين، ولا تنتقل إلى توزيعات الاختبار إلا بعد أن تعتاد الطرفية وإدارة الأقراص.
5. لا تستخدم أدوات الأمن أو اختبار الاختراق إلا على أنظمتك أو بعد إذن كتابي موثّق.
