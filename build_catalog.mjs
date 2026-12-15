import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1213-1200-0_26.1213.1200.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const outputDir = path.resolve("outputs/column_catalog");
const payload = JSON.parse(await fs.readFile(path.join(outputDir, "catalog_data.json"), "utf8"));
const workbook = Workbook.create();
const overview = workbook.worksheets.add("Özet");
const catalog = workbook.worksheets.add("Sütun kataloğu");
const duplicates = workbook.worksheets.add("Birebir kopyalar");
const review = workbook.worksheets.add("İnceleme kuyruğu");
const font = "Helvetica Neue";

function title(sheet, text, endCol) {
  sheet.showGridLines = false;
  sheet.getRange("A:A").format.columnWidth = 2.83203125;
  sheet.getRange("B2").values = [[text]];
  sheet.getRange("B3").values = [[sheet.name]];
  sheet.getRange(`B2:${endCol}2`).format.borders = { bottom: { style: "thin", color: "#B8C5D1" } };
  sheet.getRange("B2").format.font = { name: font, size: 14, bold: true, color: "#183153" };
  sheet.getRange("B3").format.font = { name: font, size: 10, color: "#65758B" };
}

function table(sheet, startRow, headers, rows, widths, name) {
  const startCol = 1;
  const matrix = [headers, ...rows];
  sheet.getRangeByIndexes(startRow - 1, startCol, matrix.length, headers.length).values = matrix;
  const region = sheet.getRangeByIndexes(startRow - 1, startCol, matrix.length, headers.length);
  region.format.font = { name: font, size: 10, color: "#1C2733" };
  region.format.rowHeight = 15;
  const header = sheet.getRangeByIndexes(startRow - 1, startCol, 1, headers.length);
  header.format.fill = "#DCE8F3";
  header.format.font = { name: font, size: 10, bold: true, color: "#17324D" };
  header.format.rowHeight = 24;
  for (let i = 0; i < widths.length; i++) sheet.getRangeByIndexes(0, i + 1, startRow + matrix.length, 1).format.columnWidth = widths[i];
  const t = sheet.tables.add(region.address, true, name);
  t.showFilterButton = true;
  sheet.freezePanes.freezeRows(startRow);
  return t;
}

title(overview, "NSCH 2023 sütun sınıflaması", "H");
overview.getRange("B5:C10").values = [
  ["Kayıt sayısı", payload.row_count],
  ["Sütun sayısı", payload.column_count],
  ["PDF açıklamasıyla eşleşen", payload.documented_count],
  ["Birebir kopya grubu", payload.duplicate_group_count],
  ["Kaynak", "NSCH 2023 ML CSV"],
  ["Kapsam", "Bu dosyadaki değerler üzerinden ön inceleme"],
];
overview.getRange("B5:C10").format.font = { name: font, size: 10, color: "#1C2733" };
overview.getRange("B5:B10").format.font.bold = true;
overview.getRange("B:B").format.columnWidth = 34;
overview.getRange("C:C").format.columnWidth = 58;
overview.getRange("B13:C13").values = [["Konu grubu", "Sütun sayısı"]];
overview.getRange("B14:C" + (13 + payload.summary.length)).values = payload.summary.map(x => [x["Konu grubu"], x["Sütun sayısı"]]);
overview.getRange("B13:C13").format.fill = "#DCE8F3";
overview.getRange("B13:C13").format.font = { name: font, size: 10, bold: true, color: "#17324D" };
overview.getRange("E5").values = [["Nasıl okunur"]];
overview.getRange("E5").format.font = { name: font, size: 10, bold: true, color: "#17324D" };
overview.getRange("E6:E9").values = [
  ["Konu grubu, PDF eşleşmesi veya sütun adı/blok sırasına dayalı bir ilk sınıflamadır."],
  ["90, 95, 99 gibi değerler sütun bazında doğrulanmadan eksik değer sayılmamalıdır."],
  ["Birebir kopya, bu veri sürümünde eşit değer demektir; tanımların aynı olduğu varsayılmaz."],
  ["Ön karar model için nihai özellik listesi değildir; İnceleme kuyruğunu ekipçe kontrol edin."],
];
overview.getRange("E:E").format.columnWidth = 88;
overview.getRange("E6:E9").format.font = { name: font, size: 10, color: "#1C2733" };

title(catalog, "811 sütunun tamamı", "V");
const headers = Object.keys(payload.rows[0]);
const values = payload.rows.map(row => headers.map(h => row[h]));
table(catalog, 5, headers, values,
  [8, 31, 25, 31, 47, 64, 15, 14, 13, 15, 11, 11, 11, 11, 11, 11, 11, 15, 75, 31, 59],
  "ColumnCatalog");
catalog.getRange(`I6:R${5 + values.length}`).setNumberFormat("#,##0");

title(duplicates, "Birebir aynı değerleri taşıyan sütunlar", "D");
table(duplicates, 5, ["Grup", "Sütun sayısı", "Sütunlar"],
  payload.duplicates.map(x => [x.Grup, x["Sütun sayısı"], x.Sütunlar]),
  [15, 19, 105], "ExactDuplicates");

title(review, "Öncelikli inceleme", "F");
const flagged = payload.rows.filter(x => x["Ön karar"] !== "Aday; kod doğrulaması gerekli");
table(review, 5, ["Sıra", "Sütun", "Konu grubu", "Ön karar", "Gerekçe / kontrol"],
  flagged.map(x => [x["Sıra"], x["Sütun"], x["Konu grubu"], x["Ön karar"], x["Gerekçe / kontrol"]]),
  [9, 34, 34, 32, 72], "ReviewQueue");

workbook.recalculate();
const check = await workbook.inspect({ kind: "table", sheetId: "Sütun kataloğu", range: "B5:V8", maxChars: 3000, tableMaxRows: 4, tableMaxCols: 8 });
console.log(check.ndjson);
for (const sheet of [overview, catalog, duplicates, review]) {
  const range = sheet === overview ? "B2:H20" : "B2:F10";
  const preview = await workbook.render({ sheetName: sheet.name, range, scale: 1, format: "png" });
  await fs.writeFile(path.join(outputDir, `${sheet.name}.png`), new Uint8Array(await preview.arrayBuffer()));
}
const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(path.join(outputDir, "NSCH_2023_sutun_katalogu.xlsx"));
console.log("Exported workbook");
