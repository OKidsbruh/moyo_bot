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

document.getElementById("quest-button").addEventListener("click", function() {
    const randomIndex = Math.floor(Math.random() * QUEST_TASKS.length);
    document.getElementById("quest-text").textContent = QUEST_TASKS[randomIndex];
});

document.getElementById("inventory-button").addEventListener("click", function() {
    const inventoryList = document.getElementById("inventory-list");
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
});
