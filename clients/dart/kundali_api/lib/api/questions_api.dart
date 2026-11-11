//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class QuestionsApi {
  QuestionsApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Ask Question
  ///
  /// Ask a question (\"When will I get married?\") in English or Hindi, or pick a topic from the list when ``intake.needs_topic`` was true. Returns the top 3 windows (relative score, strong / moderate / weak indicators, reasons), delaying factors, the monthly score series and a likelihood label; never a certainty or a percentage. Timings come only from engine calculations.  * A general **health and wellbeing** outlook is answered gently from   the 1st and 6th houses, always suggesting a doctor; specific diseases,   diagnosis, surgery outcomes, death and lifespan are refused. * A question about **another person** (\"When will my son marry?\") is   answered only when asked on that person's saved family profile; on   your own profile it is refused, asking you to select theirs. * Other sensitive questions (gambling, harming others) are refused.  Every answer is stored with one prediction per window for later check-ins (idempotent for the same question on the same day).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [QuestionIn] questionIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> askQuestionWithHttpInfo(String profileId, QuestionIn questionIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/questions'
      .replaceAll('{profile_id}', profileId);

    // ignore: prefer_final_locals
    Object? postBody = questionIn;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (acceptLanguage != null) {
      headerParams[r'Accept-Language'] = parameterToString(acceptLanguage);
    }

    const contentTypes = <String>['application/json'];


    return apiClient.invokeAPI(
      path,
      'POST',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Ask Question
  ///
  /// Ask a question (\"When will I get married?\") in English or Hindi, or pick a topic from the list when ``intake.needs_topic`` was true. Returns the top 3 windows (relative score, strong / moderate / weak indicators, reasons), delaying factors, the monthly score series and a likelihood label; never a certainty or a percentage. Timings come only from engine calculations.  * A general **health and wellbeing** outlook is answered gently from   the 1st and 6th houses, always suggesting a doctor; specific diseases,   diagnosis, surgery outcomes, death and lifespan are refused. * A question about **another person** (\"When will my son marry?\") is   answered only when asked on that person's saved family profile; on   your own profile it is refused, asking you to select theirs. * Other sensitive questions (gambling, harming others) are refused.  Every answer is stored with one prediction per window for later check-ins (idempotent for the same question on the same day).
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [QuestionIn] questionIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<QuestionAnswerResponse?> askQuestion(String profileId, QuestionIn questionIn, { String? acceptLanguage, }) async {
    final response = await askQuestionWithHttpInfo(profileId, questionIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'QuestionAnswerResponse',) as QuestionAnswerResponse;
    
    }
    return null;
  }

  /// List Questions
  ///
  /// Question history, newest first.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] cursor:
  ///   next_cursor from the previous page
  ///
  /// * [int] limit:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> listQuestionsWithHttpInfo(String profileId, { String? cursor, int? limit, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/questions'
      .replaceAll('{profile_id}', profileId);

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (cursor != null) {
      queryParams.addAll(_queryParams('', 'cursor', cursor));
    }
    if (limit != null) {
      queryParams.addAll(_queryParams('', 'limit', limit));
    }

    if (acceptLanguage != null) {
      headerParams[r'Accept-Language'] = parameterToString(acceptLanguage);
    }

    const contentTypes = <String>[];


    return apiClient.invokeAPI(
      path,
      'GET',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// List Questions
  ///
  /// Question history, newest first.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] cursor:
  ///   next_cursor from the previous page
  ///
  /// * [int] limit:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<QuestionPageResponse?> listQuestions(String profileId, { String? cursor, int? limit, String? acceptLanguage, }) async {
    final response = await listQuestionsWithHttpInfo(profileId,  cursor: cursor, limit: limit, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'QuestionPageResponse',) as QuestionPageResponse;
    
    }
    return null;
  }
}
