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


/// tests for FeedbackApi
void main() {
  // final instance = FeedbackApi();

  group('tests for FeedbackApi', () {
    // List Pending Feedback
    //
    // Predictions across your profiles whose window has ended and that await a check-in, oldest first, with the question in your language.
    //
    //Future<PendingFeedbackPageResponse> listPendingFeedback({ String cursor, int limit, String acceptLanguage }) async
    test('test listPendingFeedback', () async {
      // TODO
    });

    // Submit Horoscope Reaction
    //
    // Thumbs up/down on a horoscope (one per horoscope; the last one counts). Engagement only: never used as an accuracy label.
    //
    //Future<ReactionResponse> submitHoroscopeReaction(ReactionIn reactionIn, { String acceptLanguage }) async
    test('test submitHoroscopeReaction', () async {
      // TODO
    });

    // Submit Prediction Feedback
    //
    // Did it happen? Allowed once the prediction window has ended (409 ``feedback_not_due`` before); answering again revises it.
    //
    //Future<FeedbackResponse> submitPredictionFeedback(String predictionId, FeedbackIn feedbackIn, { String acceptLanguage }) async
    test('test submitPredictionFeedback', () async {
      // TODO
    });

  });
}
