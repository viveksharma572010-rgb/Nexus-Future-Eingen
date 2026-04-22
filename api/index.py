// npm install axios technicalindicators prompt-sync

const axios = require("axios");
const { RSI, EMA } = require("technicalindicators");
const prompt = require("prompt-sync")();

// ================= BRAND =================
const BOT_NAME = "NEXUS FUTURE ENGINE";
const DEVELOPER = "Chandan";

// ================= USER INPUT =================
const startTime = prompt("⏰ Start Time (HH:MM): ");
const endTime = prompt("⏰ End Time (HH:MM): ");
const timeframe = parseInt(prompt("📊 Timeframe (1/2/5): "));
const minAccuracy = parseInt(prompt("🎯 Min Accuracy %: "));

// ================= PAIRS =================
const OTC_PAIRS = [
    "EUR/USD OTC","GBP/USD OTC","USD/JPY OTC","USD/CHF OTC","AUD/USD OTC","USD/CAD OTC",
    "EUR/GBP OTC","EUR/JPY OTC","GBP/JPY OTC","AUD/JPY OTC","NZD/USD OTC",
    "EUR/AUD OTC","GBP/AUD OTC",

    "USD/BRL OTC","USD/MXN OTC","USD/COP OTC","USD/ARS OTC",
    "USD/CLP OTC","USD/PEN OTC","USD/TRY OTC","USD/PKR OTC",
    "USD/BDT OTC","USD/ZAR OTC","USD/SGD OTC","USD/THB OTC","USD/HKD OTC",

    "BTC/USD OTC","ETH/USD OTC","LTC/USD OTC","XRP/USD OTC",
    "Gold OTC","Silver OTC","Oil OTC"
];

const LIVE_PAIRS = [
    "EUR/USD","GBP/USD","USD/JPY","USD/CHF","AUD/USD","USD/CAD","NZD/USD",
    "EUR/GBP","EUR/JPY","GBP/JPY","AUD/JPY","EUR/AUD","GBP/AUD","EUR/CHF","GBP/CHF"
];

// ================= HELPERS =================
function cleanPair(pair) {
    return pair
        .replace(" OTC","")
        .replace("/","")
        .replace("Gold","XAUUSD")
        .replace("Silver","XAGUSD")
        .replace("Oil","WTI");
}

async function getData(symbol) {
    try {
        let url = `https://api.binance.com/api/v3/klines?symbol=${symbol}&interval=${timeframe}m&limit=200`;
        let res = await axios.get(url);
        return res.data.map(c => parseFloat(c[4]));
    } catch {
        return null;
    }
}

async function analyze(pair) {
    let symbol = cleanPair(pair);
    let closes = await getData(symbol);

    if (!closes || closes.length < 50) return null;

    let rsi = RSI.calculate({ values: closes, period: 14 });
    let ema50 = EMA.calculate({ values: closes, period: 50 });
    let ema200 = EMA.calculate({ values: closes, period: 200 });

    let r = rsi.at(-1);
    let e50 = ema50.at(-1);
    let e200 = ema200.at(-1);
    let price = closes.at(-1);

    let trend = e50 > e200 ? "UP" : "DOWN";

    let confidence = 0;
    if (trend === "UP") confidence += 40;
    if (trend === "DOWN") confidence += 40;
    if (r < 30) confidence += 60;
    if (r > 70) confidence += 60;

    if (r < 30 && trend === "UP" && price > e50) {
        return { signal: "CALL", confidence };
    }

    if (r > 70 && trend === "DOWN" && price < e50) {
        return { signal: "PUT", confidence };
    }

    return null;
}

function generateSlots(start, end, tf) {
    let slots = [];
    let current = new Date(`2024-01-01 ${start}`);
    let endTime = new Date(`2024-01-01 ${end}`);

    while (current < endTime) {
        current.setMinutes(current.getMinutes() + tf);
        slots.push(current.toTimeString().slice(0,5));
    }

    return slots;
}

// ================= MAIN =================
(async () => {

    console.clear();

    console.log(`
╔════════════════════════════════════╗
        ⚡ ${BOT_NAME} ⚡
╚════════════════════════════════════╝
👨‍💻 Developer : ${DEVELOPER}

⏱ Timeframe : ${timeframe}m
🎯 Accuracy  : ${minAccuracy}%
⏰ Range     : ${startTime} → ${endTime}
`);

    let slots = generateSlots(startTime, endTime, timeframe);

    let otcResults = [];
    let liveResults = [];

    // OTC
    for (let pair of OTC_PAIRS) {
        let res = await analyze(pair);
        if (!res || res.confidence < minAccuracy) continue;

        for (let time of slots) {
            otcResults.push(`
╔═══ OTC SIGNAL ═══╗
⏰ ${time}
📊 ${pair}
📈 ${res.signal}
🎯 ${res.confidence}%
╚══════════════════╝
            `);
        }
    }

    // LIVE
    for (let pair of LIVE_PAIRS) {
        let res = await analyze(pair);
        if (!res || res.confidence < (minAccuracy - 10)) continue;

        for (let time of slots) {
            liveResults.push(`
╔═══ LIVE SIGNAL ═══╗
⏰ ${time}
📊 ${pair}
📈 ${res.signal}
🎯 ${res.confidence}%
╚═══════════════════╝
            `);
        }
    }

    if (otcResults.length === 0 && liveResults.length === 0) {
        console.log("\n❌ No strong signals found");
        return;
    }

    if (otcResults.length > 0) {
        console.log("\n🔥 OTC MARKET SIGNALS 🔥");
        console.log("══════════════════════════");
        console.log(otcResults.slice(0, 10).join("\n"));
    }

    if (liveResults.length > 0) {
        console.log("\n🌐 LIVE MARKET SIGNALS 🌐");
        console.log("══════════════════════════");
        console.log(liveResults.slice(0, 10).join("\n"));
    }

})();
