export const translations = {
  en: {
    announcement: 'Free standard delivery in Bulgaria on orders over €100',
    navigation: {
      label: 'Main navigation',
      home: 'Luma Camera home',
      products: 'Equipment',
      policies: 'Customer care',
      about: 'About us',
      contact: 'Contact',
      trackOrder: 'Track order',
    },
    storeBadge: 'Specialist store',
    switchLanguage: 'Switch to Bulgarian',
    cartLabel: 'Shopping bag',
    cartShortLabel: 'Bag',
    cartAdded: 'added to the bag',
    hero: {
      eyebrow: 'Independent camera store',
      title: 'Gear chosen by people who shoot.',
      description:
        'New and carefully inspected pre-owned cameras, lenses, lighting, and studio equipment for photographers who need clear answers before they buy.',
      action: 'Explore equipment',
      secondaryAction: 'How we work',
      caption: 'Studio-tested equipment · Sofia, Bulgaria',
    },
    benefitsLabel: 'Store benefits',
    benefits: [
      {
        title: 'Inspected gear',
        description:
          'Every pre-owned item is tested and individually described.',
      },
      {
        title: 'Clear compatibility',
        description:
          'Mount, power, and accessory requirements shown before purchase.',
      },
      {
        title: 'Tracked delivery',
        description: 'Secure packing and tracking for every equipment order.',
      },
      {
        title: 'Real support',
        description:
          'Bilingual assistance with policies, products, and orders.',
      },
    ],
    catalog: {
      eyebrow: 'Equipment catalog',
      title: 'A focused collection for real work.',
      description:
        'A compact selection of cameras, lenses, lighting, and accessories with the details photographers actually need.',
      buyButton: 'Add to bag',
      details: 'View details',
      searchLabel: 'Search equipment',
      searchPlaceholder: 'Product, category, or SKU',
      filtersLabel: 'Product categories',
      resultCount: 'products',
      loadingTitle: 'Loading equipment',
      loadingDescription:
        'The current catalog is being requested from the store.',
      errorTitle: 'The catalog is temporarily unavailable',
      errorDescription:
        'Start the store API and refresh the page to try again.',
      emptyTitle: 'No matching equipment',
      emptyDescription: 'Try another category or a shorter search phrase.',
    },
    editorial: {
      eyebrow: 'Pre-owned, without the guesswork',
      title: 'Every mark described. Every function checked.',
      description:
        'Used photography equipment should come with evidence. We record cosmetic wear, included accessories, shutter count where available, and the results of our functional inspection.',
      points: [
        'Individual condition grade and photographs',
        'Sensor, focus, controls, ports, and mounts checked',
        'Six-month warranty unless another period is displayed',
      ],
      action: 'Read about our inspection process',
      imageAlt: 'Photography equipment inspection in a studio',
    },
    policiesSection: {
      eyebrow: 'Customer care',
      title: 'Useful answers before you order.',
      description:
        'Delivery, returns, warranty, compatibility, and the way we inspect pre-owned equipment.',
      readMore: 'Read policy',
      viewAll: 'See all policies',
    },
    supportCta: {
      eyebrow: 'Order support',
      title: 'Already placed an order?',
      description:
        'Check its current status and see whether cancellation is still available.',
      action: 'Track an order',
    },
    productModal: {
      close: 'Close product details',
      sku: 'SKU',
      inStock: 'In stock',
      condition: 'Condition',
      included: 'Included in the box',
      compatibility: 'Compatibility',
      warranty: 'Warranty',
      specifications: 'Key specifications',
      addToCart: 'Add to bag',
      deliveryNote: 'Available for delivery across Bulgaria.',
    },
    policiesPage: {
      eyebrow: 'Customer information',
      title: 'Clear policies, written for photographers.',
      description:
        'Everything you need to know about delivery, payments, returns, warranties, product condition, and compatibility.',
      documentLabel: 'Policy',
      updated: 'Last reviewed: December 2026',
      back: 'All policies',
      helpText: 'Still unsure how a rule applies to your order or equipment?',
    },
    orderPage: {
      eyebrow: 'Order desk',
      title: 'Track an order and available actions.',
      description:
        'Enter your order number to see its current status and available actions.',
    },
    aboutPage: {
      eyebrow: 'About Luma Camera',
      title: 'A small store built around better information.',
      description:
        'Luma Camera is an independent specialist retailer for photography, lighting, and studio equipment.',
      imageAlt: 'Professional photography studio equipment',
      storyEyebrow: 'Our approach',
      storyTitle:
        'Photography equipment is easier to buy when the details are honest.',
      story: [
        'The catalog is intentionally compact. Each product includes compatibility notes, condition details, exact accessories, and warranty information instead of a long list of nearly identical products.',
        'The store combines structured product data, written policies, order information, and an AI assistant. This makes it possible to answer practical questions while keeping sensitive actions, such as order cancellation, under customer control.',
      ],
      values: [
        {
          title: 'Specific over vague',
          description:
            'We describe exact mounts, dimensions, condition, and package contents.',
        },
        {
          title: 'Tested before listed',
          description:
            'Pre-owned items follow a repeatable inspection and grading process.',
        },
        {
          title: 'Human control',
          description:
            'The assistant can help, but consequential actions always require confirmation.',
        },
      ],
    },
    contactPage: {
      eyebrow: 'Contact',
      title: 'Talk to the equipment desk.',
      description:
        'Ask about compatibility, product condition, package contents, warranty, or an existing order.',
      details: [
        {
          label: 'Customer support',
          value: 'support@lumacamera.bg',
          note: 'Replies within one business day.',
        },
        {
          label: 'Working hours',
          value: 'Monday–Friday · 09:00–18:00',
          note: 'Europe/Sofia time zone.',
        },
        {
          label: 'Showroom',
          value: 'Sofia, Bulgaria',
          note: 'Visits and equipment consultations by appointment.',
        },
      ],
      form: {
        name: 'Name',
        namePlaceholder: 'Your name',
        email: 'Email',
        message: 'Message',
        messagePlaceholder:
          'Tell us which product or order you need help with.',
        submit: 'Send message',
      },
    },
    orderLookup: {
      eyebrow: 'Live order data',
      title: 'Find your order.',
      description:
        'Enter your order number to check its current status and available actions.',
      label: 'Order number',
      placeholder: 'Order number',
      submit: 'Check order',
      hint: 'You can find the number in your order confirmation email.',
      loading: 'Checking order...',
      resultTitle: 'Order details',
      orderNumber: 'Order',
      status: 'Status',
      canCancel: 'This order can be canceled.',
      cannotCancel: 'This order can no longer be canceled.',
      cancelAction: 'Cancel order',
      cancelQuestion: 'Are you sure you want to cancel this order?',
      confirmCancel: 'Yes, cancel order',
      keepOrder: 'Keep order',
      canceling: 'Canceling order...',
      canceledSuccess: 'The order was canceled successfully.',
      statuses: {
        pending: 'Pending',
        processing: 'Processing',
        shipped: 'Shipped',
        delivered: 'Delivered',
        canceled: 'Canceled',
      },
      errors: {
        ORDER_NOT_FOUND: 'Order not found.',
        ORDER_REQUEST_FAILED:
          'Could not connect to the server. Please try again.',
        CONFIRMATION_REQUIRED: 'Cancellation requires confirmation.',
        CANCELLATION_NOT_ALLOWED: 'This order can no longer be canceled.',
        CANCELLATION_REQUEST_FAILED:
          'Could not cancel the order. Please try again.',
      },
    },
    footer: {
      note: 'Photography equipment selected, inspected, and described by specialists.',
      store: 'Store',
      support: 'Customer care',
    },
    chatWidget: {
      title: 'Luma assistant',
      status: 'Online · AI customer support',
      assistantLabel: 'Luma assistant',
      customerLabel: 'You',
      welcome:
        'Hello! I can help with products, delivery, returns, warranties, order status, and cancellation.',
      launcher: 'Ask Luma',
      open: 'Open customer support chat',
      close: 'Close customer support chat',
      inputLabel: 'Message',
      placeholder: 'Ask about a product, policy, or order…',
      confirmationPlaceholder: 'Choose an action above to continue',
      send: 'Send message',
      loading: 'The assistant is preparing an answer',
      sources: 'Sources',
      inStock: 'In stock',
      outOfStock: 'Out of stock',
      confirm: 'Confirm cancellation',
      decline: 'Keep order',
      approved: 'Yes, cancel the order.',
      rejected: 'No, keep the order.',
      error: 'I could not connect to customer support. Please try again.',
      footerNote: 'Answers are based on store information and order data.',
    },
  },

  bg: {
    announcement:
      'Безплатна стандартна доставка в България за поръчки над €100',
    navigation: {
      label: 'Главно меню',
      home: 'Начална страница на Luma Camera',
      products: 'Оборудване',
      policies: 'За клиенти',
      about: 'За нас',
      contact: 'Контакти',
      trackOrder: 'Проследяване',
    },
    storeBadge: 'Специализиран магазин',
    switchLanguage: 'Switch to English',
    cartLabel: 'Кошница',
    cartShortLabel: 'Кошница',
    cartAdded: 'е добавен в кошницата',
    hero: {
      eyebrow: 'Специализиран фотомагазин',
      title: 'Техника, подбрана от хора, които снимат.',
      description:
        'Нови и внимателно проверени употребявани фотоапарати, обективи, осветление и студийна техника с ясна информация преди покупка.',
      action: 'Разгледай оборудването',
      secondaryAction: 'Как работим',
      caption: 'Тествано в студио · София, България',
    },
    benefitsLabel: 'Предимства на магазина',
    benefits: [
      {
        title: 'Проверена техника',
        description:
          'Всеки употребяван продукт се тества и описва индивидуално.',
      },
      {
        title: 'Ясна съвместимост',
        description:
          'Байонетът, захранването и изискванията са посочени предварително.',
      },
      {
        title: 'Проследима доставка',
        description: 'Сигурна опаковка и проследяване за всяка поръчка.',
      },
      {
        title: 'Реална поддръжка',
        description: 'Двуезична помощ за условия, продукти и поръчки.',
      },
    ],
    catalog: {
      eyebrow: 'Каталог',
      title: 'Подбрана техника за истинска работа.',
      description:
        'Компактна селекция от фотоапарати, обективи, осветление и аксесоари с информацията, която фотографите действително търсят.',
      buyButton: 'Добави',
      details: 'Виж детайли',
      searchLabel: 'Търсене в каталога',
      searchPlaceholder: 'Продукт, категория или артикул',
      filtersLabel: 'Категории продукти',
      resultCount: 'продукта',
      loadingTitle: 'Зареждаме продуктите',
      loadingDescription: 'Актуалният каталог се заявява от магазина.',
      errorTitle: 'Каталогът временно не е достъпен',
      errorDescription: 'Стартирайте API на магазина и обновете страницата.',
      emptyTitle: 'Няма намерени продукти',
      emptyDescription:
        'Опитайте друга категория или по-кратка дума за търсене.',
    },
    editorial: {
      eyebrow: 'Употребявана техника без догадки',
      title: 'Всяка следа е описана. Всяка функция е проверена.',
      description:
        'Употребяваната фототехника трябва да се продава с доказателства. Описваме козметичните следи, включените аксесоари, броя кадри, когато е наличен, и резултатите от функционалната проверка.',
      points: [
        'Индивидуална оценка и снимки на състоянието',
        'Проверка на сензор, фокус, бутони, портове и байонети',
        'Шестмесечна гаранция, освен ако не е посочено друго',
      ],
      action: 'Прочети за процеса на проверка',
      imageAlt: 'Проверка на фототехника в студио',
    },
    policiesSection: {
      eyebrow: 'За клиенти',
      title: 'Полезни отговори преди поръчка.',
      description:
        'Доставка, връщане, гаранция, съвместимост и начинът, по който проверяваме употребяваната техника.',
      readMore: 'Прочети условията',
      viewAll: 'Всички условия',
    },
    supportCta: {
      eyebrow: 'Помощ за поръчки',
      title: 'Вече направихте поръчка?',
      description:
        'Проверете текущия статус и дали отмяната все още е възможна.',
      action: 'Проследи поръчка',
    },
    productModal: {
      close: 'Затвори детайлите',
      sku: 'Артикул',
      inStock: 'В наличност',
      condition: 'Състояние',
      included: 'В комплекта',
      compatibility: 'Съвместимост',
      warranty: 'Гаранция',
      specifications: 'Основни характеристики',
      addToCart: 'Добави в кошницата',
      deliveryNote: 'Предлага се с доставка в цяла България.',
    },
    policiesPage: {
      eyebrow: 'Информация за клиенти',
      title: 'Ясни условия, написани за фотографи.',
      description:
        'Всичко за доставката, плащането, връщането, гаранцията, състоянието и съвместимостта.',
      documentLabel: 'Условия',
      updated: 'Последен преглед: декември 2026 г.',
      back: 'Всички условия',
      helpText:
        'Не сте сигурни как дадено правило се отнася за вашата поръчка или техника?',
    },
    orderPage: {
      eyebrow: 'Поръчки',
      title: 'Проследяване и налични действия.',
      description:
        'Въведете номера на поръчката, за да видите текущия статус и наличните действия.',
    },
    aboutPage: {
      eyebrow: 'За Luma Camera',
      title: 'Малък магазин, изграден около по-добра информация.',
      description:
        'Luma Camera е независим специализиран магазин за фотографска, осветителна и студийна техника.',
      imageAlt: 'Професионална фототехника в студио',
      storyEyebrow: 'Нашият подход',
      storyTitle:
        'Фототехниката се купува по-лесно, когато информацията е честна.',
      story: [
        'Каталогът е умишлено компактен. Всеки продукт има информация за съвместимостта, състоянието, точните аксесоари и гаранцията вместо дълъг списък от почти еднакви артикули.',
        'Магазинът обединява структурирани данни за продукти, писмени условия, информация за поръчки и AI асистент. Така практичните въпроси получават отговор, а важните действия остават под контрола на клиента.',
      ],
      values: [
        {
          title: 'Конкретно вместо общо',
          description:
            'Посочваме точните байонети, размери, състояние и съдържание на комплекта.',
        },
        {
          title: 'Проверено преди публикуване',
          description:
            'Употребяваната техника преминава повтаряем процес на проверка и оценка.',
        },
        {
          title: 'Човешки контрол',
          description:
            'Асистентът помага, но важните действия винаги изискват потвърждение.',
        },
      ],
    },
    contactPage: {
      eyebrow: 'Контакти',
      title: 'Свържете се с продуктовия екип.',
      description:
        'Попитайте за съвместимост, състояние, съдържание на комплекта, гаранция или съществуваща поръчка.',
      details: [
        {
          label: 'Обслужване на клиенти',
          value: 'support@lumacamera.bg',
          note: 'Отговаряме до един работен ден.',
        },
        {
          label: 'Работно време',
          value: 'Понеделник–петък · 09:00–18:00',
          note: 'Часова зона Europe/Sofia.',
        },
        {
          label: 'Шоурум',
          value: 'София, България',
          note: 'Посещения и консултации с предварително записване.',
        },
      ],
      form: {
        name: 'Име',
        namePlaceholder: 'Вашето име',
        email: 'Имейл',
        message: 'Съобщение',
        messagePlaceholder:
          'Посочете продукта или поръчката, за която имате въпрос.',
        submit: 'Изпрати съобщение',
      },
    },
    orderLookup: {
      eyebrow: 'Данни за поръчка',
      title: 'Намерете поръчката си.',
      description:
        'Въведете номера на поръчката, за да проверите нейния статус и наличните действия.',
      label: 'Номер на поръчка',
      placeholder: 'Номер на поръчка',
      submit: 'Провери поръчката',
      hint: 'Номерът е посочен в имейла за потвърждение на поръчката.',
      loading: 'Проверяваме поръчката...',
      resultTitle: 'Данни за поръчката',
      orderNumber: 'Поръчка',
      status: 'Статус',
      canCancel: 'Тази поръчка може да бъде отменена.',
      cannotCancel: 'Тази поръчка вече не може да бъде отменена.',
      cancelAction: 'Отмени поръчката',
      cancelQuestion: 'Сигурни ли сте, че искате да отмените тази поръчка?',
      confirmCancel: 'Да, отмени поръчката',
      keepOrder: 'Запази поръчката',
      canceling: 'Отменяме поръчката...',
      canceledSuccess: 'Поръчката беше отменена успешно.',
      statuses: {
        pending: 'Чакаща',
        processing: 'В обработка',
        shipped: 'Изпратена',
        delivered: 'Доставена',
        canceled: 'Отменена',
      },
      errors: {
        ORDER_NOT_FOUND: 'Поръчката не е намерена.',
        ORDER_REQUEST_FAILED: 'Неуспешна връзка със сървъра. Опитайте отново.',
        CONFIRMATION_REQUIRED: 'Отмяната изисква потвърждение.',
        CANCELLATION_NOT_ALLOWED: 'Тази поръчка вече не може да бъде отменена.',
        CANCELLATION_REQUEST_FAILED:
          'Поръчката не можа да бъде отменена. Опитайте отново.',
      },
    },
    footer: {
      note: 'Фототехника, подбрана, проверена и описана от специалисти.',
      store: 'Магазин',
      support: 'За клиенти',
    },
    chatWidget: {
      title: 'Luma асистент',
      status: 'Онлайн · AI обслужване на клиенти',
      assistantLabel: 'Luma асистент',
      customerLabel: 'Вие',
      welcome:
        'Здравейте! Мога да помогна с продукти, доставка, връщане, гаранция, статус и отмяна на поръчка.',
      launcher: 'Попитайте Luma',
      open: 'Отвори чата за обслужване на клиенти',
      close: 'Затвори чата за обслужване на клиенти',
      inputLabel: 'Съобщение',
      placeholder: 'Попитайте за продукт, условие или поръчка…',
      confirmationPlaceholder: 'Изберете действие по-горе, за да продължите',
      send: 'Изпрати съобщение',
      loading: 'Асистентът подготвя отговор',
      sources: 'Източници',
      inStock: 'В наличност',
      outOfStock: 'Изчерпан',
      confirm: 'Потвърди отмяната',
      decline: 'Запази поръчката',
      approved: 'Да, отменете поръчката.',
      rejected: 'Не, запазете поръчката.',
      error: 'Неуспешна връзка с обслужването на клиенти. Опитайте отново.',
      footerNote:
        'Отговорите използват информацията на магазина и данните за поръчки.',
    },
  },
}
