
const tg = window.Telegram?.WebApp || null;

if (tg) {
    tg.ready();
    tg.expand();
}

const QUEST_TASKS = [
    "🗺️ Знайди стару карту, яка веде до загубленого міста.",
    "🐉 Відшукай драконяче яйце у таємничій печері.",
    "🏰 Досліди покинутий замок і знайди скарб.",
    "🌲 Пройди крізь зачарований ліс та знайди магічне дерево.",
    "💎 Знайди кристал, який виконує одне бажання."
];

const INVENTORY_POOL = [
    "⚔️ Срібний меч",
    "🛡️ Магічний щит",
    "💎 Кристал сили",
    "🧪 Зілля здоров'я",
    "🗝️ Золотий ключ",
    "📜 Стародавній сувій"
];

// Варіанти настрою провідника
const MOOD_PHRASES = [
    "Сповнений енергії та готовий підкорювати гори!",
    "Задумливо дивлюся на зоряне небо...",
    "Трохи втомився біля багаття, але чекаю на похід.",
    "Сьогодні чудовий день для нових пригод!",
    "Відчуваю, що на нас чекає щось загадкове..."
];

// Лічильник дій за поточний сеанс
let clickCount = 0;
let currentTask = "";

// Знаходимо елементи сторінки
const questButton = document.getElementById("quest-button");
const inventoryButton = document.getElementById("inventory-button");
const moodButton = document.getElementById("mood-button");

const questText = document.getElementById("quest-text");
const inventoryList = document.getElementById("inventory-list");
const moodText = document.getElementById("mood-text");

const questTimestamp = document.getElementById("quest-timestamp");
const inventoryTimestamp = document.getElementById("inventory-timestamp");
const moodTimestamp = document.getElementById("mood-timestamp");
const clickCountText = document.getElementById("click-count");

// Оновлюємо час картки та збільшуємо загальний лічильник
function registerAction(timestampElement) {
    const currentTime = new Date().toLocaleTimeString("uk-UA", {
        hour12: false
    });

    timestampElement.textContent = `Оновлено о ${currentTime}`;

    clickCount++;
    clickCountText.textContent = clickCount;
}

// Генеруємо нове завдання
questButton.addEventListener("click", function() {
    const randomIndex = Math.floor(Math.random() * QUEST_TASKS.length);

    currentTask = QUEST_TASKS[randomIndex];
    questText.textContent = currentTask;

    if (tg) {
        tg.MainButton.setText("Надіслати завдання в чат 🚀");
        tg.MainButton.show();
    }

    registerAction(questTimestamp);
});

// Надсилаємо завдання в Telegram
if (tg) {
    tg.MainButton.onClick(function() {
        if (currentTask) {
            tg.sendData(JSON.stringify({
                type: "quest",
                task: currentTask
            }));
        }
    });
}

// Генеруємо вміст наплічника
inventoryButton.addEventListener("click", function() {
    const availableItems = [...INVENTORY_POOL];

    inventoryList.innerHTML = "";

    for (let i = 0; i < 3; i++) {
        const randomIndex = Math.floor(Math.random() * availableItems.length);
        const item = availableItems[randomIndex];

        const listItem = document.createElement("li");
        listItem.textContent = item;
        inventoryList.appendChild(listItem);

        availableItems.splice(randomIndex, 1);
    }

    registerAction(inventoryTimestamp);
});

// Випадково обираємо настрій провідника
moodButton.addEventListener("click", function() {
    const randomIndex = Math.floor(Math.random() * MOOD_PHRASES.length);
    moodText.textContent = MOOD_PHRASES[randomIndex];

    registerAction(moodTimestamp);
});
