import backgroundSetImage from '../assets/products/background-set.jpg'
import lightKitImage from '../assets/products/light-kit.jpg'
import memoryCardImage from '../assets/products/memory-card.jpg'
import mirrorlessCameraImage from '../assets/products/mirrorless-camera.jpg'
import primeLensImage from '../assets/products/prime-lens.jpg'
import reflectorImage from '../assets/products/reflector.jpg'
import speedlightImage from '../assets/products/speedlight.jpg'
import tripodImage from '../assets/products/tripod.jpg'
import zoomLensImage from '../assets/products/zoom-lens.jpg'

export const productCategories = [
  { id: 'all', label: { en: 'All gear', bg: 'Всички продукти' } },
  { id: 'cameras', label: { en: 'Cameras', bg: 'Фотоапарати' } },
  { id: 'lenses', label: { en: 'Lenses', bg: 'Обективи' } },
  { id: 'lighting', label: { en: 'Lighting', bg: 'Осветление' } },
  { id: 'accessories', label: { en: 'Accessories', bg: 'Аксесоари' } },
]

export const products = [
  {
    id: 'luma-m4-mirrorless-camera',
    sku: 'CAM-LM4-001',
    brand: 'Luma',
    categoryId: 'cameras',
    name: {
      en: 'Luma M4 Mirrorless Camera',
      bg: 'Безогледален фотоапарат Luma M4',
    },
    category: { en: 'Cameras', bg: 'Фотоапарати' },
    description: {
      en: 'A compact 24 MP camera for travel, portraits, and everyday assignments.',
      bg: 'Компактен 24 MP фотоапарат за пътуване, портрети и ежедневна работа.',
    },
    price: 1199,
    currency: 'EUR',
    image: mirrorlessCameraImage,
    badge: { en: 'New', bg: 'Нов' },
    condition: { en: 'New', bg: 'Нов' },
    conditionDetails: {
      en: 'Factory-sealed body. The package was opened only for a visual inventory check.',
      bg: 'Фабрично запечатан корпус. Опаковката е отворена само за визуална проверка на комплекта.',
    },
    stock: 3,
    included: {
      en: 'Camera body, battery, USB-C cable, strap, body cap, and user guide.',
      bg: 'Тяло, батерия, USB-C кабел, ремък, капачка за тялото и ръководство.',
    },
    compatibility: {
      en: 'Uses the Luma X lens mount and accepts UHS-I and UHS-II SD cards.',
      bg: 'Използва байонет Luma X и поддържа SD карти UHS-I и UHS-II.',
    },
    warranty: {
      en: '24-month store warranty.',
      bg: '24 месеца гаранция от магазина.',
    },
    specs: {
      en: [
        ['Sensor', '24 MP APS-C CMOS'],
        ['Video', '4K up to 30 fps'],
        ['Stabilization', '5-axis in-body'],
        ['Weight', '410 g with battery'],
      ],
      bg: [
        ['Сензор', '24 MP APS-C CMOS'],
        ['Видео', '4K до 30 fps'],
        ['Стабилизация', '5-осева в тялото'],
        ['Тегло', '410 g с батерия'],
      ],
    },
  },
  {
    id: 'luma-m4-pre-owned',
    sku: 'CAM-LM4-U02',
    brand: 'Luma',
    categoryId: 'cameras',
    name: {
      en: 'Luma M4 Camera — Pre-owned',
      bg: 'Фотоапарат Luma M4 — употребяван',
    },
    category: { en: 'Cameras', bg: 'Фотоапарати' },
    description: {
      en: 'A tested pre-owned body with 18,420 shutter actuations and light cosmetic wear.',
      bg: 'Проверено употребявано тяло с 18 420 кадъра и леки козметични следи.',
    },
    price: 829,
    currency: 'EUR',
    image: mirrorlessCameraImage,
    badge: { en: 'Pre-owned', bg: 'Употребяван' },
    condition: { en: 'Excellent', bg: 'Отлично' },
    conditionDetails: {
      en: 'Minor marks on the base plate. Sensor, controls, card slots, and ports passed inspection.',
      bg: 'Леки следи по долната плоча. Сензорът, бутоните, слотовете и портовете са проверени.',
    },
    stock: 1,
    included: {
      en: 'Camera body, original battery, third-party charger, strap, and body cap. No retail box.',
      bg: 'Тяло, оригинална батерия, зарядно от друг производител, ремък и капачка. Без оригинална кутия.',
    },
    compatibility: {
      en: 'Uses the Luma X lens mount and accepts UHS-I and UHS-II SD cards.',
      bg: 'Използва байонет Luma X и поддържа SD карти UHS-I и UHS-II.',
    },
    warranty: {
      en: '6-month store warranty.',
      bg: '6 месеца гаранция от магазина.',
    },
    specs: {
      en: [
        ['Shutter count', '18,420'],
        ['Sensor', '24 MP APS-C CMOS'],
        ['Video', '4K up to 30 fps'],
        ['Condition grade', 'Excellent / A-'],
      ],
      bg: [
        ['Брой кадри', '18 420'],
        ['Сензор', '24 MP APS-C CMOS'],
        ['Видео', '4K до 30 fps'],
        ['Оценка на състоянието', 'Отлично / A-'],
      ],
    },
  },
  {
    id: 'luma-85-portrait-lens',
    sku: 'LEN-L85-018',
    brand: 'Luma',
    categoryId: 'lenses',
    name: {
      en: 'Luma 85mm f/1.8 Portrait',
      bg: 'Портретен обектив Luma 85mm f/1.8',
    },
    category: { en: 'Lenses', bg: 'Обективи' },
    description: {
      en: 'A bright portrait prime with quiet autofocus and soft background separation.',
      bg: 'Светлосилен портретен обектив с тих автофокус и меко отделяне на фона.',
    },
    price: 479,
    currency: 'EUR',
    image: primeLensImage,
    badge: { en: 'Portrait pick', bg: 'За портрети' },
    condition: { en: 'New', bg: 'Нов' },
    conditionDetails: {
      en: 'New retail unit with clean optics and full manufacturer packaging.',
      bg: 'Нов продукт с чиста оптика и пълна фабрична опаковка.',
    },
    stock: 5,
    included: {
      en: 'Lens, front and rear caps, lens hood, soft pouch, and documentation.',
      bg: 'Обектив, предна и задна капачка, сенник, мек калъф и документация.',
    },
    compatibility: {
      en: 'Native Luma X mount. Works on Luma M-series cameras without an adapter.',
      bg: 'Байонет Luma X. Работи с фотоапарати Luma M без адаптер.',
    },
    warranty: {
      en: '24-month store warranty.',
      bg: '24 месеца гаранция от магазина.',
    },
    specs: {
      en: [
        ['Focal length', '85 mm'],
        ['Maximum aperture', 'f/1.8'],
        ['Filter thread', '67 mm'],
        ['Minimum focus', '0.8 m'],
      ],
      bg: [
        ['Фокусно разстояние', '85 mm'],
        ['Максимална бленда', 'f/1.8'],
        ['Филтър', '67 mm'],
        ['Минимален фокус', '0.8 m'],
      ],
    },
  },
  {
    id: 'luma-24-70-pro-zoom',
    sku: 'LEN-L2470-028',
    brand: 'Luma',
    categoryId: 'lenses',
    name: {
      en: 'Luma 24–70mm f/2.8 Pro Zoom',
      bg: 'Обектив Luma 24–70mm f/2.8 Pro',
    },
    category: { en: 'Lenses', bg: 'Обективи' },
    description: {
      en: 'A constant-aperture zoom for events, editorial work, and studio sessions.',
      bg: 'Зуум с постоянна бленда за събития, редакционна работа и студийни сесии.',
    },
    price: 1390,
    currency: 'EUR',
    image: zoomLensImage,
    badge: { en: 'Pro series', bg: 'Pro серия' },
    condition: { en: 'New', bg: 'Нов' },
    conditionDetails: {
      en: 'New retail unit. Focus and zoom rings were checked before dispatch.',
      bg: 'Нов продукт. Пръстените за фокус и зуум се проверяват преди изпращане.',
    },
    stock: 2,
    included: {
      en: 'Lens, caps, petal hood, padded case, tripod collar, and documentation.',
      bg: 'Обектив, капачки, сенник, подплатен калъф, стативна скоба и документация.',
    },
    compatibility: {
      en: 'Native Luma X full-frame mount. Also works on APS-C Luma M cameras with a cropped field of view.',
      bg: 'Пълноформатен байонет Luma X. Работи и с APS-C фотоапарати Luma M с кроп фактор.',
    },
    warranty: {
      en: '24-month store warranty.',
      bg: '24 месеца гаранция от магазина.',
    },
    specs: {
      en: [
        ['Focal range', '24–70 mm'],
        ['Maximum aperture', 'f/2.8'],
        ['Filter thread', '82 mm'],
        ['Weather sealing', 'Yes'],
      ],
      bg: [
        ['Фокусен диапазон', '24–70 mm'],
        ['Максимална бленда', 'f/2.8'],
        ['Филтър', '82 mm'],
        ['Защита от атмосферни условия', 'Да'],
      ],
    },
  },
  {
    id: 'luma-pro-light-kit',
    sku: 'LGT-LP2-100',
    brand: 'Luma',
    categoryId: 'lighting',
    name: { en: 'Luma Pro LED Light Kit', bg: 'LED комплект Luma Pro' },
    category: { en: 'Lighting', bg: 'Осветление' },
    description: {
      en: 'Two adjustable LED panels with stands and removable soft diffusers.',
      bg: 'Два регулируеми LED панела със стойки и подвижни меки дифузори.',
    },
    price: 1599,
    currency: 'EUR',
    image: lightKitImage,
    badge: { en: 'Studio kit', bg: 'Студиен комплект' },
    condition: { en: 'New', bg: 'Нов' },
    conditionDetails: {
      en: 'New complete kit. Both fixtures are burn-in tested for 30 minutes before dispatch.',
      bg: 'Нов пълен комплект. Двата панела се тестват 30 минути преди изпращане.',
    },
    stock: 2,
    included: {
      en: 'Two LED panels, two stands, diffusers, power adapters, cables, and carrying cases.',
      bg: 'Два LED панела, две стойки, дифузори, адаптери, кабели и транспортни чанти.',
    },
    compatibility: {
      en: '100–240 V AC input. The fixtures do not support batteries or DMX control.',
      bg: 'Захранване 100–240 V AC. Панелите не поддържат батерии или DMX управление.',
    },
    warranty: {
      en: '24-month store warranty.',
      bg: '24 месеца гаранция от магазина.',
    },
    specs: {
      en: [
        ['Output', '2 × 100 W'],
        ['Color temperature', '3200–5600 K'],
        ['CRI', '96+'],
        ['Stand height', 'Up to 220 cm'],
      ],
      bg: [
        ['Мощност', '2 × 100 W'],
        ['Цветна температура', '3200–5600 K'],
        ['CRI', '96+'],
        ['Височина на стойките', 'До 220 cm'],
      ],
    },
  },
  {
    id: 'luma-ttl-speedlight',
    sku: 'LGT-S60-X01',
    brand: 'Luma',
    categoryId: 'lighting',
    name: { en: 'Luma S60 TTL Speedlight', bg: 'Светкавица Luma S60 TTL' },
    category: { en: 'Lighting', bg: 'Осветление' },
    description: {
      en: 'A portable TTL flash with radio control, tilt, swivel, and high-speed sync.',
      bg: 'Преносима TTL светкавица с радио управление, въртене и високоскоростен синхрон.',
    },
    price: 249,
    currency: 'EUR',
    image: speedlightImage,
    badge: { en: 'New', bg: 'Нов' },
    condition: { en: 'New', bg: 'Нов' },
    conditionDetails: {
      en: 'New unit. Flash output, hot shoe contacts, and radio trigger are tested before dispatch.',
      bg: 'Нов продукт. Мощността, контактите и радио синхронът се тестват преди изпращане.',
    },
    stock: 7,
    included: {
      en: 'Flash, mini stand, protective pouch, diffuser cap, and user guide. Batteries are not included.',
      bg: 'Светкавица, мини стойка, калъф, дифузна капачка и ръководство. Батерии не са включени.',
    },
    compatibility: {
      en: 'This version supports Luma X TTL cameras. Other cameras can use manual center-pin mode only.',
      bg: 'Тази версия поддържа TTL за Luma X. Други фотоапарати могат да използват само ръчен режим.',
    },
    warranty: {
      en: '24-month store warranty.',
      bg: '24 месеца гаранция от магазина.',
    },
    specs: {
      en: [
        ['Guide number', 'GN 60'],
        ['Zoom', '20–200 mm'],
        ['Sync', 'Up to 1/8000 s'],
        ['Power', '4 × AA'],
      ],
      bg: [
        ['Водещо число', 'GN 60'],
        ['Зуум', '20–200 mm'],
        ['Синхрон', 'До 1/8000 s'],
        ['Захранване', '4 × AA'],
      ],
    },
  },
  {
    id: 'seamless-background-set',
    sku: 'STU-BG3-220',
    brand: 'Luma',
    categoryId: 'accessories',
    name: { en: 'Seamless Background Set', bg: 'Комплект безшевни фонове' },
    category: { en: 'Studio accessories', bg: 'Студийни аксесоари' },
    description: {
      en: 'Three washable backgrounds in neutral colors with a portable support system.',
      bg: 'Три перящи се фона в неутрални цветове с преносима система за окачване.',
    },
    price: 249,
    currency: 'EUR',
    image: backgroundSetImage,
    badge: { en: 'Bestseller', bg: 'Бестселър' },
    condition: { en: 'New', bg: 'Нов' },
    conditionDetails: {
      en: 'New set packed in two carrying bags.',
      bg: 'Нов комплект, опакован в две транспортни чанти.',
    },
    stock: 4,
    included: {
      en: 'White, grey, and black backgrounds, two stands, crossbar, six clamps, and two bags.',
      bg: 'Бял, сив и черен фон, две стойки, напречна греда, шест щипки и две чанти.',
    },
    compatibility: {
      en: 'The support fits backgrounds up to 3 m wide. Maximum recommended load is 8 kg.',
      bg: 'Системата е за фонове до 3 m ширина. Препоръчително максимално натоварване: 8 kg.',
    },
    warranty: {
      en: '24-month warranty on the support system.',
      bg: '24 месеца гаранция за носещата система.',
    },
    specs: {
      en: [
        ['Background size', '3 × 6 m'],
        ['Stand height', 'Up to 260 cm'],
        ['Crossbar width', 'Up to 300 cm'],
        ['Material', 'Polyester'],
      ],
      bg: [
        ['Размер на фоновете', '3 × 6 m'],
        ['Височина', 'До 260 cm'],
        ['Ширина', 'До 300 cm'],
        ['Материал', 'Полиестер'],
      ],
    },
  },
  {
    id: 'carbon-travel-tripod',
    sku: 'ACC-TRI-C42',
    brand: 'Luma',
    categoryId: 'accessories',
    name: { en: 'Carbon Travel Tripod C42', bg: 'Карбонов статив C42' },
    category: { en: 'Tripods', bg: 'Стативи' },
    description: {
      en: 'A compact carbon tripod with an Arca-compatible ball head for travel and location work.',
      bg: 'Компактен карбонов статив с Arca-съвместима глава за пътуване и снимки на терен.',
    },
    price: 310,
    currency: 'EUR',
    image: tripodImage,
    badge: { en: 'Travel pick', bg: 'За пътуване' },
    condition: { en: 'New', bg: 'Нов' },
    conditionDetails: {
      en: 'New unit with tested leg locks and head movement.',
      bg: 'Нов продукт с проверени заключващи механизми и движение на главата.',
    },
    stock: 6,
    included: {
      en: 'Tripod, ball head, Arca plate, short center column, hex keys, and padded bag.',
      bg: 'Статив, сферична глава, Arca плочка, къса централна колона, ключове и подплатен калъф.',
    },
    compatibility: {
      en: 'Standard 1/4-inch camera screw and Arca-Swiss compatible quick-release plate.',
      bg: 'Стандартен 1/4-инчов винт и Arca-Swiss съвместима бързосменяема плочка.',
    },
    warranty: {
      en: '24-month store warranty.',
      bg: '24 месеца гаранция от магазина.',
    },
    specs: {
      en: [
        ['Maximum height', '162 cm'],
        ['Folded length', '43 cm'],
        ['Load capacity', '12 kg'],
        ['Weight', '1.35 kg'],
      ],
      bg: [
        ['Максимална височина', '162 cm'],
        ['Сгънат размер', '43 cm'],
        ['Товароносимост', '12 kg'],
        ['Тегло', '1.35 kg'],
      ],
    },
  },
  {
    id: 'collapsible-reflector',
    sku: 'ACC-REF-110',
    brand: 'Luma',
    categoryId: 'accessories',
    name: { en: '5-in-1 Reflector 110 cm', bg: 'Рефлектор 5 в 1 — 110 cm' },
    category: { en: 'Light modifiers', bg: 'Светлинни модификатори' },
    description: {
      en: 'A portable five-surface reflector for portraits, products, and natural-light sessions.',
      bg: 'Преносим рефлектор с пет повърхности за портрети, продукти и естествена светлина.',
    },
    price: 79.5,
    currency: 'EUR',
    image: reflectorImage,
    badge: { en: 'In stock', bg: 'В наличност' },
    condition: { en: 'New', bg: 'Нов' },
    conditionDetails: {
      en: 'New, folded in the original carrying pouch.',
      bg: 'Нов, сгънат в оригиналния транспортен калъф.',
    },
    stock: 12,
    included: {
      en: 'Translucent core, reversible gold/silver and white/black covers, and carrying pouch.',
      bg: 'Полупрозрачна основа, двустранни златно/сребърно и бяло/черно покрития и калъф.',
    },
    compatibility: {
      en: 'Handheld use or mounting on any reflector arm with a 110 cm capacity.',
      bg: 'За ръчна употреба или стойка за рефлектор с капацитет 110 cm.',
    },
    warranty: {
      en: '24-month warranty on the frame.',
      bg: '24 месеца гаранция за рамката.',
    },
    specs: {
      en: [
        ['Diameter', '110 cm'],
        ['Surfaces', 'Gold, silver, white, black, translucent'],
        ['Folded size', '40 cm'],
        ['Weight', '720 g'],
      ],
      bg: [
        ['Диаметър', '110 cm'],
        ['Повърхности', 'Златна, сребърна, бяла, черна, прозрачна'],
        ['Сгънат размер', '40 cm'],
        ['Тегло', '720 g'],
      ],
    },
  },
  {
    id: 'memory-card-128',
    sku: 'MEM-SD-128P',
    brand: 'Luma',
    categoryId: 'accessories',
    name: { en: 'Pro SDXC 128 GB UHS-II', bg: 'Карта Pro SDXC 128 GB UHS-II' },
    category: { en: 'Storage', bg: 'Памет' },
    description: {
      en: 'A V60-rated memory card for high-resolution bursts and 4K video recording.',
      bg: 'Карта памет V60 за серии с висока резолюция и запис на 4K видео.',
    },
    price: 89.9,
    currency: 'EUR',
    image: memoryCardImage,
    badge: { en: 'V60', bg: 'V60' },
    condition: { en: 'New', bg: 'Нов' },
    conditionDetails: {
      en: 'Factory-sealed retail package.',
      bg: 'Фабрично запечатана търговска опаковка.',
    },
    stock: 18,
    included: {
      en: 'One SDXC memory card and protective case.',
      bg: 'Една SDXC карта памет и защитна кутийка.',
    },
    compatibility: {
      en: 'Works in SDXC devices. UHS-II speed requires a UHS-II compatible camera or reader.',
      bg: 'Работи със SDXC устройства. UHS-II скоростта изисква съвместим фотоапарат или четец.',
    },
    warranty: {
      en: '60-month limited warranty.',
      bg: '60 месеца ограничена гаранция.',
    },
    specs: {
      en: [
        ['Capacity', '128 GB'],
        ['Bus', 'UHS-II'],
        ['Video class', 'V60'],
        ['Read speed', 'Up to 280 MB/s'],
      ],
      bg: [
        ['Капацитет', '128 GB'],
        ['Шина', 'UHS-II'],
        ['Видео клас', 'V60'],
        ['Четене', 'До 280 MB/s'],
      ],
    },
  },
]
