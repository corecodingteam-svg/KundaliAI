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


/// tests for EventsApi
void main() {
  // final instance = EventsApi();

  group('tests for EventsApi', () {
    // Create Life Event
    //
    // Record a life event. Month/year precision: send the first day of the month/year. Rejects future dates, dates before birth and duplicates (409 ``duplicate_event``). Notes are encrypted at rest.
    //
    //Future<LifeEventResponse> createLifeEvent(String profileId, LifeEventIn lifeEventIn, { String acceptLanguage }) async
    test('test createLifeEvent', () async {
      // TODO
    });

    // Create Life Event Batch
    //
    // Onboarding: 3-5 past events in one request, stored all or nothing.
    //
    //Future<LifeEventListResponse> createLifeEventBatch(String profileId, LifeEventBatchIn lifeEventBatchIn, { String acceptLanguage }) async
    test('test createLifeEventBatch', () async {
      // TODO
    });

    // Delete Life Event
    //
    // Delete a life event.
    //
    //Future deleteLifeEvent(String profileId, String eventId, { String acceptLanguage }) async
    test('test deleteLifeEvent', () async {
      // TODO
    });

    // List Life Events
    //
    // Life events of a profile, by date.
    //
    //Future<LifeEventPageResponse> listLifeEvents(String profileId, { String cursor, int limit, String acceptLanguage }) async
    test('test listLifeEvents', () async {
      // TODO
    });

  });
}
