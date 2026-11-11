//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

import 'package:kundali_api/api.dart';
import 'package:test/test.dart';


/// tests for HoroscopeApi
void main() {
  // final instance = HoroscopeApi();

  group('tests for HoroscopeApi', () {
    // Get Generic Horoscope
    //
    // Generic horoscope by Moon sign (Chandra Lagna, transits only). Pre-generated nightly by Celery Beat and served from the cache; computed on demand for other dates. Public and CDN-cacheable until the period ends (ETag for revalidation).
    //
    //Future<HoroscopeResponse> getGenericHoroscope(SignKey moonSign, { HoroscopePeriod period, DateTime date, String acceptLanguage }) async
    test('test getGenericHoroscope', () async {
      // TODO
    });

    // Get Personal Horoscope
    //
    // Personalised horoscope from dasha, transits from Moon and Lagna, Ashtakavarga and active yogas (yearly: Varshphal-lite). Computed on the first request per profile and period, then cached until the period ends; its checkable predictions are stored for later check-ins.
    //
    //Future<HoroscopeResponse> getPersonalHoroscope(String profileId, { HoroscopePeriod period, DateTime date, String acceptLanguage }) async
    test('test getPersonalHoroscope', () async {
      // TODO
    });

  });
}
