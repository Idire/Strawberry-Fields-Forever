// Log of salinity (EC) and pH measured by hand. Keeps the last 200 readings in flash, so they survive power cuts and updates.
// The pages are /readings (table) and /readings.csv (for a spreadsheet).
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <string>

namespace hand {

constexpr uint16_t NONE = 0xFFFF;
struct Reading { uint32_t time; uint16_t ec, ph; };      // hundredths, NONE = not measured
struct Log {
  static constexpr uint32_t SIZE = 200;
  uint32_t total;                                        // ever saved, the newest is at (total - 1) % SIZE
  uint32_t count;
  Reading items[SIZE];

  void add(uint32_t time, float ec, float ph) {          // 0 means not measured
    items[total % SIZE] = {time, to_store(ec), to_store(ph)};
    total++;
    if (count < SIZE) count++;
  }
  void remove_last() {
    if (count == 0) return;
    total--; count--;
  }
  const Reading &newest(uint32_t back) const { return items[(total - 1 - back) % SIZE]; }
  static uint16_t to_store(float v) { return v > 0 ? (uint16_t) lroundf(v * 100) : NONE; }
};

inline std::string number(uint16_t v) {
  if (v == NONE) return "";
  char b[12]; snprintf(b, sizeof b, "%u.%02u", v / 100, v % 100); return b;
}
inline std::string when(uint32_t t, const char *format) {
  time_t s = t; struct tm tm; char b[24];
  localtime_r(&s, &tm); strftime(b, sizeof b, format, &tm); return b;
}
inline std::string values(const Reading &r) {
  std::string s;
  if (r.ec != NONE) s += "EC " + number(r.ec);
  if (r.ph != NONE) s += (s.empty() ? "pH " : "  pH ") + number(r.ph);
  return s;
}
inline std::string last_line(const Log &log, const char *format) {
  if (log.count == 0) return "No readings yet";
  return when(log.newest(0).time, format) + "  " + values(log.newest(0));
}
inline std::string csv(const Log &log) {                 // oldest first
  std::string s = "time,EC mS/cm,pH\r\n";
  for (uint32_t i = log.count; i-- > 0;) {
    const Reading &r = log.newest(i);
    s += when(r.time, "%Y-%m-%d %H:%M") + "," + number(r.ec) + "," + number(r.ph) + "\r\n";
  }
  return s;
}
inline std::string page(const Log &log) {                // newest first
  std::string s = "<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Hand readings</title>"
                  "<style>body{font:17px sans-serif;margin:16px}td,th{padding:6px 16px 6px 0;text-align:left;border-bottom:1px solid #ccc}</style>"
                  "<h1>Hand readings</h1><p><a href='/'>Enter a reading</a> &middot; <a href='/readings.csv' download='readings.csv'>Download for a spreadsheet</a>"
                  "<table><tr><th>Time<th>EC, mS/cm<th>pH";
  for (uint32_t i = 0; i < log.count; i++) {
    const Reading &r = log.newest(i);
    s += "<tr><td>" + when(r.time, "%Y-%m-%d %H:%M") + "<td>" + number(r.ec) + "<td>" + number(r.ph);
  }
  return s + "</table></html>";
}

}  // namespace hand

#ifdef USE_ESP32
#include "esphome/components/web_server_base/web_server_base.h"
#include "esphome/core/preferences.h"

namespace hand {

inline Log log{};
inline esphome::ESPPreferenceObject store;

class Pages : public AsyncWebHandler {
 public:
  bool canHandle(AsyncWebServerRequest *request) const override {
    char b[AsyncWebServerRequest::URL_BUF_SIZE];
    auto url = request->url_to(b);
    return request->method() == HTTP_GET && (url == "/readings" || url == "/readings.csv");
  }
  void handleRequest(AsyncWebServerRequest *request) override {
    char b[AsyncWebServerRequest::URL_BUF_SIZE];
    bool as_csv = request->url_to(b) == "/readings.csv";
    request->send(request->beginResponse(200, as_csv ? "text/csv" : "text/html", as_csv ? csv(log) : page(log)));
  }
};

inline void start() {
  store = esphome::global_preferences->make_preference<Log>(0x48414E44, true);
  if (!store.load(&log) || log.count > Log::SIZE || log.count > log.total) log = Log{};
  esphome::web_server_base::global_web_server_base->add_handler(new Pages());
}
inline bool keep() { return store.save(&log) && esphome::global_preferences->sync(); }   // write now, not at the next minute

}  // namespace hand
#endif
