/**
 * "Budilnik": YouTube izoh botini har 10 daqiqada uyg'otadi.
 * Google Apps Script'da (callcentrtehnounit@gmail.com) ishlaydi, bepul.
 *
 * Bir marta sozlash:
 * 1) Loyiha sozlamalari (⚙️) -> Script properties -> GITHUB_TOKEN nomi bilan GitHub tokenini qo'shing
 * 2) yoqish() funksiyasini bir marta ishga tushiring (Run)
 */

const REPO = "muhammadYunu5/yt-bot";
const WORKFLOW = "bot.yml";

function uygot() {
  const token = PropertiesService.getScriptProperties().getProperty("GITHUB_TOKEN");
  const res = UrlFetchApp.fetch(
    `https://api.github.com/repos/${REPO}/actions/workflows/${WORKFLOW}/dispatches`,
    {
      method: "post",
      contentType: "application/json",
      headers: {
        Authorization: "Bearer " + token,
        Accept: "application/vnd.github+json",
      },
      payload: JSON.stringify({ ref: "main" }),
      muteHttpExceptions: true,
    }
  );
  console.log("GitHub javobi: " + res.getResponseCode()); // 204 = hammasi joyida
}

function yoqish() {
  ScriptApp.getProjectTriggers().forEach((t) => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger("uygot").timeBased().everyMinutes(10).create();
  uygot();
}
