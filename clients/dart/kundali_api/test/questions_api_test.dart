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


/// tests for QuestionsApi
void main() {
  // final instance = QuestionsApi();

  group('tests for QuestionsApi', () {
    // Ask Question
    //
    // Ask a question (\"When will I get married?\") in English or Hindi, or pick a topic from the list when ``intake.needs_topic`` was true. Returns the top 3 windows (relative score, strong / moderate / weak indicators, reasons), delaying factors, the monthly score series and a likelihood label; never a certainty or a percentage. Timings come only from engine calculations.  * A general **health and wellbeing** outlook is answered gently from   the 1st and 6th houses, always suggesting a doctor; specific diseases,   diagnosis, surgery outcomes, death and lifespan are refused. * A question about **another person** (\"When will my son marry?\") is   answered only when asked on that person's saved family profile; on   your own profile it is refused, asking you to select theirs. * Other sensitive questions (gambling, harming others) are refused.  Every answer is stored with one prediction per window for later check-ins (idempotent for the same question on the same day).
    //
    //Future<QuestionAnswerResponse> askQuestion(String profileId, QuestionIn questionIn, { String acceptLanguage }) async
    test('test askQuestion', () async {
      // TODO
    });

    // List Questions
    //
    // Question history, newest first.
    //
    //Future<QuestionPageResponse> listQuestions(String profileId, { String cursor, int limit, String acceptLanguage }) async
    test('test listQuestions', () async {
      // TODO
    });

  });
}
