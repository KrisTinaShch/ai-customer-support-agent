export const policies = [
  {
    id: 'shipping-delivery',
    number: '01',
    content: {
      en: {
        title: 'Shipping & delivery',
        summary:
          'Processing times, delivery methods, tracking, and address changes.',
        lead: 'We prepare and pack photography equipment carefully, with tracked delivery throughout Bulgaria.',
        sections: [
          {
            heading: 'Order processing',
            paragraphs: [
              'Orders placed before 14:00 on a business day are normally prepared on the same day. Later orders, weekend orders, and public-holiday orders are prepared on the next business day.',
              'Processing may take longer during promotions or periods of unusually high demand.',
            ],
          },
          {
            heading: 'Delivery methods and timing',
            bullets: [
              'Standard delivery: normally 2–4 business days after dispatch.',
              'Express delivery: normally 1–2 business days after dispatch.',
              'Standard delivery is free for orders worth at least €100.',
              'Express delivery is charged separately regardless of order value.',
            ],
          },
          {
            heading: 'Tracking and address changes',
            paragraphs: [
              'A tracking number is sent by email after dispatch. Tracking information may take up to 12 hours to appear on the carrier website.',
              'The delivery address can be changed only before the order has been packed. It cannot be changed after transfer to the carrier.',
            ],
          },
        ],
      },
      bg: {
        title: 'Доставка и проследяване',
        summary:
          'Срокове за обработка, методи за доставка, проследяване и промяна на адрес.',
        lead: 'Подготвяме и опаковаме фототехниката внимателно и предлагаме проследима доставка в цяла България.',
        sections: [
          {
            heading: 'Обработка на поръчката',
            paragraphs: [
              'Поръчки, направени преди 14:00 часа в работен ден, обикновено се подготвят в същия ден. Поръчките след този час, през почивни дни или празници се обработват на следващия работен ден.',
              'Обработката може да отнеме повече време по време на промоции или периоди с необичайно голямо търсене.',
            ],
          },
          {
            heading: 'Методи и срокове',
            bullets: [
              'Стандартна доставка: обикновено 2–4 работни дни след изпращането.',
              'Експресна доставка: обикновено 1–2 работни дни след изпращането.',
              'Стандартната доставка е безплатна за поръчки на стойност поне €100.',
              'Експресната доставка се заплаща отделно независимо от стойността.',
            ],
          },
          {
            heading: 'Проследяване и промяна на адрес',
            paragraphs: [
              'След изпращането получавате номер за проследяване по имейл. Информацията може да се появи на сайта на куриера до 12 часа по-късно.',
              'Адресът може да бъде променен само преди поръчката да бъде опакована. След предаването на куриера промяна не е възможна.',
            ],
          },
        ],
      },
    },
  },
  {
    id: 'payments',
    number: '02',
    content: {
      en: {
        title: 'Payment methods',
        summary:
          'Card payments, bank transfers, cash on delivery, and payment security.',
        lead: 'Available payment methods are shown during checkout before you confirm the order.',
        sections: [
          {
            heading: 'Available methods',
            bullets: [
              'Credit or debit card through our secure payment provider.',
              'Bank transfer using the order number as the payment reference.',
              'Cash on delivery where supported by the selected carrier.',
            ],
          },
          {
            heading: 'When payment is taken',
            paragraphs: [
              'Card payments are authorized when the order is placed. A bank-transfer order is reserved for two business days while payment is pending.',
              'We never ask customers to send card numbers, security codes, or online-banking passwords through chat or email.',
            ],
          },
          {
            heading: 'Invoices and refunds',
            paragraphs: [
              'The invoice is sent electronically after dispatch. Approved refunds are returned to the original payment method within 5–7 business days.',
            ],
          },
        ],
      },
      bg: {
        title: 'Начини на плащане',
        summary: 'Плащане с карта, банков превод, наложен платеж и сигурност.',
        lead: 'Наличните начини на плащане се показват при приключване на поръчката преди потвърждение.',
        sections: [
          {
            heading: 'Налични методи',
            bullets: [
              'Кредитна или дебитна карта чрез защитен платежен оператор.',
              'Банков превод с номера на поръчката като основание.',
              'Наложен платеж, когато избраният куриер го поддържа.',
            ],
          },
          {
            heading: 'Кога се извършва плащането',
            paragraphs: [
              'Плащането с карта се оторизира при подаване на поръчката. При банков превод продуктите се пазят два работни дни, докато очакваме плащането.',
              'Никога не искаме номер на карта, код за сигурност или парола за онлайн банкиране чрез чат или имейл.',
            ],
          },
          {
            heading: 'Фактури и възстановяване на суми',
            paragraphs: [
              'Фактурата се изпраща електронно след изпращането. Одобрените суми се връщат по първоначалния начин на плащане в рамките на 5–7 работни дни.',
            ],
          },
        ],
      },
    },
  },
  {
    id: 'returns-refunds',
    number: '03',
    content: {
      en: {
        title: 'Returns & refunds',
        summary:
          'Return eligibility, excluded products, damaged deliveries, and refund timing.',
        lead: 'Unused products can be returned within 14 calendar days after delivery when all return conditions are met.',
        sections: [
          {
            heading: 'Return eligibility',
            paragraphs: [
              'The product must include its original packaging, accessories, manuals, and proof of purchase. Products with visible use or missing accessories may not qualify for a full refund.',
              'Contact support before shipping anything back. We will review the request and provide return instructions.',
            ],
          },
          {
            heading: 'Products that cannot be returned',
            bullets: [
              'Opened memory cards and other opened storage media, unless defective.',
              'Digital products, gift cards, and custom-made items.',
              'Products damaged through misuse after delivery.',
            ],
          },
          {
            heading: 'Inspection and refunds',
            paragraphs: [
              'Returned products are inspected within three business days after arrival. Approved refunds are issued within 5–7 business days.',
              'Original delivery charges are refundable only when the item was damaged, defective, or incorrect.',
            ],
          },
        ],
      },
      bg: {
        title: 'Връщане и възстановяване',
        summary:
          'Условия за връщане, изключения, повредени пратки и срокове за възстановяване.',
        lead: 'Неизползвани продукти могат да бъдат върнати до 14 календарни дни след доставката, когато са изпълнени всички условия.',
        sections: [
          {
            heading: 'Условия за връщане',
            paragraphs: [
              'Продуктът трябва да бъде с оригиналната опаковка, аксесоарите, ръководствата и документ за покупка. При следи от употреба или липсващи аксесоари пълната сума може да не бъде възстановена.',
              'Свържете се с поддръжката преди изпращане. Ще прегледаме заявката и ще дадем инструкции.',
            ],
          },
          {
            heading: 'Продукти, които не могат да бъдат върнати',
            bullets: [
              'Отворени карти памет и други носители за съхранение, освен ако са дефектни.',
              'Дигитални продукти, подаръчни карти и продукти по поръчка.',
              'Продукти, повредени от неправилна употреба след доставката.',
            ],
          },
          {
            heading: 'Проверка и възстановяване',
            paragraphs: [
              'Върнатите продукти се проверяват до три работни дни след получаването. Одобрените суми се възстановяват в рамките на 5–7 работни дни.',
              'Първоначалната доставка се възстановява само при повреден, дефектен или неправилно доставен продукт.',
            ],
          },
        ],
      },
    },
  },
  {
    id: 'warranty-service',
    number: '04',
    content: {
      en: {
        title: 'Warranty & service',
        summary:
          'Warranty periods, exclusions, claim requirements, repair, and replacement.',
        lead: 'Most new hardware includes a 24-month warranty. The exact period is always shown in the product details.',
        sections: [
          {
            heading: 'Coverage',
            paragraphs: [
              'The warranty starts on the delivery date and covers manufacturing defects during normal use. An order number or another proof of purchase is required.',
              'Pre-owned products normally include a six-month store warranty unless a different period is displayed.',
            ],
          },
          {
            heading: 'Not covered',
            bullets: [
              'Accidental, impact, or liquid damage.',
              'Improper storage, misuse, or normal cosmetic wear.',
              'Unauthorized repairs, modifications, or removed serial numbers.',
            ],
          },
          {
            heading: 'Submitting a claim',
            paragraphs: [
              'Provide the order number, product model and serial number, a detailed description, and clear photos or a short video where possible.',
              'After inspection, an approved product is repaired, replaced with an equivalent item, or refunded when neither repair nor replacement is possible.',
            ],
          },
        ],
      },
      bg: {
        title: 'Гаранция и сервиз',
        summary: 'Гаранционни срокове, изключения, заявка, ремонт и замяна.',
        lead: 'Повечето нови хардуерни продукти имат 24-месечна гаранция. Точният срок е посочен в детайлите на продукта.',
        sections: [
          {
            heading: 'Покритие',
            paragraphs: [
              'Гаранцията започва от датата на доставката и покрива производствени дефекти при нормална употреба. Необходим е номер на поръчка или друг документ за покупка.',
              'Употребяваните продукти обикновено имат шестмесечна гаранция от магазина, освен ако не е посочено друго.',
            ],
          },
          {
            heading: 'Случаи извън гаранцията',
            bullets: [
              'Случайна повреда, удар или течност.',
              'Неправилно съхранение, злоупотреба или нормално козметично износване.',
              'Неоторизиран ремонт, модификация или премахнат сериен номер.',
            ],
          },
          {
            heading: 'Подаване на заявка',
            paragraphs: [
              'Предоставете номер на поръчката, модел и сериен номер, подробно описание и ясни снимки или кратко видео, когато е възможно.',
              'След проверка одобреният продукт се ремонтира, заменя с еквивалентен или сумата се възстановява, ако ремонтът и замяната не са възможни.',
            ],
          },
        ],
      },
    },
  },
  {
    id: 'pre-owned-grading',
    number: '05',
    content: {
      en: {
        title: 'Pre-owned equipment',
        summary:
          'Condition grades, inspection process, shutter counts, and included accessories.',
        lead: 'Every pre-owned item is individually photographed, inspected, and described before it is listed.',
        sections: [
          {
            heading: 'Inspection process',
            bullets: [
              'Cameras: sensor, shutter, autofocus, controls, ports, card slots, and battery health.',
              'Lenses: optics, aperture, autofocus, stabilization, rings, mount, and filter thread.',
              'Lighting: output consistency, controls, cooling, mounts, cables, and radio functions.',
            ],
          },
          {
            heading: 'Condition grades',
            bullets: [
              'Excellent / A: fully functional with only very light cosmetic wear.',
              'Good / B: fully functional with visible signs of regular use.',
              'Fair / C: functional with heavy wear or clearly described limitations.',
            ],
          },
          {
            heading: 'What you receive',
            paragraphs: [
              'The product modal lists the exact accessories, packaging, shutter count where available, and every known cosmetic or functional issue. Accessories shown in generic photographs are not included unless listed.',
            ],
          },
        ],
      },
      bg: {
        title: 'Употребявана техника',
        summary:
          'Оценка на състоянието, проверка, брой кадри и включени аксесоари.',
        lead: 'Всеки употребяван продукт се снима, проверява и описва индивидуално преди публикуване.',
        sections: [
          {
            heading: 'Процес на проверка',
            bullets: [
              'Фотоапарати: сензор, затвор, автофокус, бутони, портове, слотове и батерия.',
              'Обективи: оптика, бленда, автофокус, стабилизация, пръстени, байонет и резба.',
              'Осветление: постоянство на мощността, управление, охлаждане, стойки, кабели и радио функции.',
            ],
          },
          {
            heading: 'Оценки на състоянието',
            bullets: [
              'Отлично / A: напълно изправно с минимални козметични следи.',
              'Добро / B: напълно изправно с видими следи от редовна употреба.',
              'Задоволително / C: работещо със значително износване или ясно описани ограничения.',
            ],
          },
          {
            heading: 'Какво получавате',
            paragraphs: [
              'В продуктовия прозорец са описани точните аксесоари, опаковката, броят кадри, когато е наличен, и всички известни козметични или функционални забележки.',
            ],
          },
        ],
      },
    },
  },
  {
    id: 'compatibility',
    number: '06',
    content: {
      en: {
        title: 'Compatibility guide',
        summary:
          'How to verify lens mounts, flash systems, memory cards, and support equipment.',
        lead: 'A similar product name does not guarantee compatibility. Check the exact model and connection standard before ordering.',
        sections: [
          {
            heading: 'Cameras and lenses',
            paragraphs: [
              'The camera mount and lens mount must match. Sensor format also changes the field of view, and some adapted combinations may lose autofocus or electronic aperture control.',
            ],
          },
          {
            heading: 'Flashes and triggers',
            paragraphs: [
              'A flash can often fire in manual center-pin mode on several cameras, but TTL and high-speed sync require the correct camera-system version.',
            ],
          },
          {
            heading: 'Cards, tripods, and studio gear',
            bullets: [
              'UHS-II cards work in compatible SDXC devices; full speed requires a UHS-II slot.',
              'Our travel tripod uses a standard 1/4-inch screw and an Arca-compatible plate.',
              'Check voltage, power connector, mounting diameter, and load limits for studio equipment.',
            ],
          },
        ],
      },
      bg: {
        title: 'Ръководство за съвместимост',
        summary:
          'Как се проверяват байонети, светкавици, карти памет и носещо оборудване.',
        lead: 'Подобното име на продукт не гарантира съвместимост. Проверете точния модел и стандарта за свързване преди поръчка.',
        sections: [
          {
            heading: 'Фотоапарати и обективи',
            paragraphs: [
              'Байонетът на фотоапарата и обектива трябва да съвпада. Форматът на сензора променя зрителното поле, а при някои адаптери може да няма автофокус или електронна бленда.',
            ],
          },
          {
            heading: 'Светкавици и синхронизатори',
            paragraphs: [
              'Много светкавици могат да работят ръчно чрез централния контакт, но TTL и високоскоростният синхрон изискват правилната версия за системата.',
            ],
          },
          {
            heading: 'Карти, стативи и студийна техника',
            bullets: [
              'UHS-II картите работят със съвместими SDXC устройства; пълната скорост изисква UHS-II слот.',
              'Стативът използва стандартен 1/4-инчов винт и Arca-съвместима плочка.',
              'За студийна техника проверете напрежение, захранващ конектор, монтажен размер и товароносимост.',
            ],
          },
        ],
      },
    },
  },
  {
    id: 'damaged-orders',
    number: '07',
    content: {
      en: {
        title: 'Damaged or incorrect orders',
        summary:
          'What to inspect, what evidence to provide, and how replacement is arranged.',
        lead: 'Contact customer support within 48 hours if a product arrives damaged or the wrong item was delivered.',
        sections: [
          {
            heading: 'Before accepting the parcel',
            paragraphs: [
              'Inspect the outer packaging where the carrier allows it. If the box is visibly crushed, wet, or opened, photograph it before removing the product.',
            ],
          },
          {
            heading: 'Information we need',
            bullets: [
              'Order number and product name.',
              'A short description of the problem.',
              'Clear photographs of the shipping box, internal packaging, product, and serial number.',
            ],
          },
          {
            heading: 'Resolution',
            paragraphs: [
              'Do not discard the packaging or ship the product without instructions. After review, we arrange collection, replacement, repair, or a full refund as appropriate.',
            ],
          },
        ],
      },
      bg: {
        title: 'Повредена или грешна поръчка',
        summary:
          'Какво да проверите, какви доказателства са нужни и как се организира замяна.',
        lead: 'Свържете се с поддръжката до 48 часа, ако продуктът е повреден или е доставен грешен артикул.',
        sections: [
          {
            heading: 'Преди приемане на пратката',
            paragraphs: [
              'Проверете външната опаковка, когато куриерът го позволява. Ако кутията е смачкана, мокра или отворена, снимайте я преди изваждането на продукта.',
            ],
          },
          {
            heading: 'Необходима информация',
            bullets: [
              'Номер на поръчката и име на продукта.',
              'Кратко описание на проблема.',
              'Ясни снимки на транспортната кутия, вътрешната опаковка, продукта и серийния номер.',
            ],
          },
          {
            heading: 'Решение',
            paragraphs: [
              'Не изхвърляйте опаковката и не изпращайте продукта без инструкции. След преглед организираме вземане, замяна, ремонт или пълно възстановяване според случая.',
            ],
          },
        ],
      },
    },
  },
  {
    id: 'order-cancellation',
    number: '08',
    content: {
      en: {
        title: 'Order changes & cancellation',
        summary:
          'When an order can be changed, canceled, or handled as a return.',
        lead: 'An order can be canceled only while its status is pending or processing.',
        sections: [
          {
            heading: 'Before packing',
            paragraphs: [
              'A pending or processing order can be canceled after the customer confirms the action. The delivery address and selected products may also be changed before packing begins.',
            ],
          },
          {
            heading: 'After dispatch',
            paragraphs: [
              'Once an order has been transferred to the carrier, it cannot be canceled and the address cannot be changed. After delivery, an eligible product can be handled through the return process.',
            ],
          },
          {
            heading: 'Refund timing',
            paragraphs: [
              'A successful cancellation releases or refunds the payment to the original method. Bank processing normally takes 5–7 business days.',
            ],
          },
        ],
      },
      bg: {
        title: 'Промяна и отмяна на поръчка',
        summary: 'Кога поръчката може да бъде променена, отменена или върната.',
        lead: 'Поръчка може да бъде отменена само докато е със статус „чакаща“ или „в обработка“.',
        sections: [
          {
            heading: 'Преди опаковане',
            paragraphs: [
              'Чакаща или обработвана поръчка може да бъде отменена след изрично потвърждение. Адресът и избраните продукти могат да бъдат променени преди опаковането.',
            ],
          },
          {
            heading: 'След изпращане',
            paragraphs: [
              'След предаването на куриера поръчката не може да бъде отменена и адресът не може да бъде променен. След доставка допустимите продукти могат да бъдат върнати по стандартната процедура.',
            ],
          },
          {
            heading: 'Срок за възстановяване',
            paragraphs: [
              'При успешна отмяна сумата се освобождава или връща по първоначалния начин на плащане. Банковата обработка обикновено отнема 5–7 работни дни.',
            ],
          },
        ],
      },
    },
  },
]

export const findPolicy = (policyId) =>
  policies.find((policy) => policy.id === policyId)
