# Arabic translation glossary

The words the Arabic translation of `real_estate_eg` and `real_estate_eg_portal` must use, so
that every screen, message and the contract PDF say the same thing the same way. Written before
the translation itself, which waits for a local Odoo: Odoo exports the exact terms (`.pot`), and
the `i18n/ar.po` files are then written from this glossary.

It extends the business glossary of the specification
([Chapter 3](business-requirements.md#3-glossary--arabic--english)); where they differ, this file
is what the screens use.

## Rules

1. **The words of the Egyptian real-estate market**, as a developer's sales office, its contracts
   and its advertisements say them (مقدم، أقساط، جدية حجز، استلام), not literal translations.
2. **One English term, one Arabic term**, everywhere: a field, its column, its filter and the
   messages that name it.
3. **Customers and staff read the same words.** The portal may phrase a sentence more simply, but
   it names things as the staff screens do.
4. **Formal and short**: Modern Standard Arabic for labels and messages, no Egyptian dialect;
   buttons are imperative verbs (احجز، أكّد، ارفض).
5. **Numbers and dates** follow the user's Odoo language settings; the translation never writes
   amounts or dates into a sentence by hand.
6. Terms marked **❓ to decide** have more than one good translation: the maintainer picks one
   before the translation starts, and this file is updated.

## Core terms

| English | Arabic | Notes |
|---|---|---|
| Real Estate (menu, app) | العقارات | |
| Developer | المطوّر العقاري | |
| Project | المشروع | Also "compound" (كمبوند) in speech; screens say المشروع. |
| Unit | الوحدة | |
| Unit code | كود الوحدة | |
| Building / floor | المبنى / الدور | |
| Area (m²) | المساحة (م²) | |
| Bedrooms | عدد الغرف | |
| List price | السعر | "Price per m²": سعر المتر |
| Expected delivery | موعد الاستلام المتوقع | The customer receives (يستلم); staff deliver (يسلّم). |
| Customer | العميل | |
| Contract | العقد | The preliminary contract (عقد ابتدائي) in the PDF title only. |
| Contract date | تاريخ العقد | |
| Payment plan | نظام السداد | Template; "Plans offered": أنظمة السداد المتاحة |
| Schedule | جدول السداد | "Generate schedule": إنشاء جدول السداد |
| Down payment | المقدم | |
| Installment | ❓ القسط | ❓ to decide: قسط (recommended, what contracts say) or دفعة. |
| Maintenance deposit | وديعة الصيانة | |
| Frequency: monthly / quarterly / semi-annual / annual | شهري / ربع سنوي / نصف سنوي / سنوي | "Every 3 months": كل 3 شهور |
| Due date | تاريخ الاستحقاق | |
| Amount / paid / remaining | المبلغ / المدفوع / المتبقي | "Outstanding" (contract total): المتبقي |
| Overdue | متأخر | "Overdue only": المتأخر فقط |
| Grace period | فترة السماح | |
| Late fee | غرامة التأخير | |
| Aging | أعمار المتأخرات | Buckets: 1–30، 31–60، 61–90، أكثر من 90 يومًا |
| At risk | ❓ متعثر | ❓ to decide: متعثر (recommended) or معرّض للخطر. Staff only. |
| Collections | التحصيل | |
| Invoice | الفاتورة | |
| Customer advances | دفعات مقدمة من العملاء | Accounting setting. |
| Cancellation | الإلغاء | "Cancel contract": إلغاء العقد |
| Retention / refund | المبلغ المحتجز / المبلغ المسترد | |
| Post-dated cheque | شيك آجل | |
| National ID | الرقم القومي | |
| Passport number | رقم جواز السفر | |
| Nationality: Egyptian / Foreign | الجنسية: مصري / أجنبي | |

## Reservations

| English | Arabic | Notes |
|---|---|---|
| Reservation | الحجز | The record; "My Reservations": حجوزاتي |
| Reservation request | طلب الحجز | "Request reservation" (button): اطلب حجز |
| Reservation amount | جدية الحجز | Never "عربون". |
| Hold / on hold | ❓ محجوزة مؤقتًا | ❓ to decide: محجوزة مؤقتًا (recommended) or قيد المراجعة. Unit state between the agent's confirmation and the payment. |
| Hold until | محجوزة حتى | "Days left": الأيام المتبقية |
| Hold days (setting) | مدة الحجز المؤقت (بالأيام) | |
| Waiting requests | طلبات في الانتظار | |

## States

The same word for a state on every screen: the status bar, the list badge, the filter and the
portal tracker.

| Record | English | Arabic |
|---|---|---|
| Reservation | Requested | مطلوب |
| | Agent Confirmed | ❓ أكّده المندوب (recommended) / مؤكّد من المندوب |
| | Reserved | محجوز |
| | Converted | تحوّل إلى عقد |
| | Rejected | مرفوض |
| | Expired | منتهي |
| Contract | Draft | مسودة |
| | Confirmed | مؤكَّد |
| | Delivered | تم التسليم |
| | Closed | ❓ مُغلق / مكتمل السداد (recommended for the portal) |
| | Cancelled | ملغي |
| Unit | Available | متاحة |
| | On Hold | محجوزة مؤقتًا |
| | Reserved | محجوزة |
| | Sold | مباعة |
| | Delivered | تم تسليمها |
| Schedule line | Scheduled | مجدول |
| | Invoiced | تمت فوترته |
| | Partially Paid | مدفوع جزئيًا |
| | Paid | مدفوع |
| | Cancelled | ملغي |
| Cheque | Held | في الخزينة |
| | Deposited | مودَع |
| | Cleared | تم تحصيله |
| | Bounced | مرتد |

Portal tracker extras: "in progress": جارٍ · "What happens next": الخطوة التالية.

## Unit types

| English | Arabic |
|---|---|
| Apartment | شقة |
| Duplex | دوبلكس |
| Chalet | شاليه |
| Twin House | توين هاوس |
| Office | مكتب |
| Retail | محل تجاري |

## People and roles

| English | Arabic | Notes |
|---|---|---|
| Sales agent | ❓ مندوب المبيعات | ❓ to decide: مندوب المبيعات (spec) or مستشار المبيعات (what many developers print on cards). "Your sales agent" on the portal: مندوب المبيعات الخاص بك |
| Sales manager | مدير المبيعات | |
| Collections officer | مسؤول التحصيل | |
| Accountant | المحاسب | |
| Customer (portal user) | العميل | |

## Screens and buttons (staff)

| English | Arabic |
|---|---|
| Projects / Units / Contracts | المشاريع / الوحدات / العقود |
| Reservations / Requests / Unassigned | الحجوزات / الطلبات / بدون مندوب |
| Payment Plans | أنظمة السداد |
| Due This Month | المستحق هذا الشهر |
| Overdue Analysis | تحليل المتأخرات |
| At-Risk Contracts | العقود المتعثرة |
| Cheques / Cheques to Deposit | الشيكات / شيكات للإيداع |
| Import Units | استيراد الوحدات |
| Configuration | الإعدادات |
| Confirm / Reject / Reserve | تأكيد / رفض / حجز |
| Confirm Request | تأكيد الطلب |
| Create Contract | إنشاء عقد |
| Generate Schedule | إنشاء جدول السداد |
| Deliver | تسليم |
| Cancel Contract | إلغاء العقد |
| Bill Late Fees | فوترة غرامات التأخير |
| Deposit (a cheque) | إيداع |
| Customer Portal (form tab) | بوابة العملاء |
| Photos (the first is the cover) | الصور (الأولى هي صورة الغلاف) |
| Floor plan | ❓ المسقط الأفقي (recommended) / الرسم الهندسي |
| Description (portal) | الوصف (للبوابة) |
| Plans Offered | أنظمة السداد المتاحة |

## Portal pages

| English | Arabic |
|---|---|
| Customer portal | بوابة العملاء |
| Available Units | الوحدات المتاحة |
| My Reservations / My Contracts | حجوزاتي / عقودي |
| View details | التفاصيل |
| Request reservation / Send request | اطلب حجز / إرسال الطلب |
| Request sent | تم إرسال الطلب |
| Payment plans | أنظمة السداد |
| Installment schedule | جدول الأقساط |
| About the project | عن المشروع |
| Down payment from | مقدم يبدأ من |
| Next installment | القسط القادم |
| Open the contract | عرض العقد |
| Browse available units | تصفّح الوحدات المتاحة |
| This unit is no longer offered | هذه الوحدة لم تعد معروضة |
| Nothing to pay yet | لا يوجد مبلغ مطلوب الآن |
| All projects / All types / Any | كل المشاريع / كل الأنواع / الكل |
| Previous / Next / Page 1 of 3 | السابق / التالي / صفحة 1 من 3 |

## Messages

Error messages are full sentences that say what is wrong and what to do, as in English. Examples
of the style:

| English | Arabic |
|---|---|
| Unit HNC-B07-0302 is not available. | الوحدة HNC-B07-0302 غير متاحة. |
| You already have an open reservation for this unit. | لديك بالفعل طلب حجز مفتوح لهذه الوحدة. |
| An Egyptian customer needs a valid 14-digit national ID. | يجب إدخال رقم قومي صحيح من 14 رقمًا للعميل المصري. |
| Missing or invalid CSRF token: reload the page and try again. | انتهت صلاحية الصفحة: أعد تحميلها وحاول مرة أخرى. |

## Not translated

- Codes and references: unit codes (`HNC-B07-0302`), contract and reservation references
  (`NH/2026/00042`, `RES/2026/0007`).
- Names of people, projects and companies.
- The API: error codes (`not_found`, `csrf_failed`), field names and the OpenAPI file stay in
  English; only the human `message` is translated.
