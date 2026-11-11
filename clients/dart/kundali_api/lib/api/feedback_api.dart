//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class FeedbackApi {
  FeedbackApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// List Pending Feedback
  ///
  /// Predictions across your profiles whose window has ended and that await a check-in, oldest first, with the question in your language.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] cursor:
  ///   next_cursor from the previous page
  ///
  /// * [int] limit:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> listPendingFeedbackWithHttpInfo({ String? cursor, int? limit, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/feedback/pending';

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

  /// List Pending Feedback
  ///
  /// Predictions across your profiles whose window has ended and that await a check-in, oldest first, with the question in your language.
  ///
  /// Parameters:
  ///
  /// * [String] cursor:
  ///   next_cursor from the previous page
  ///
  /// * [int] limit:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<PendingFeedbackPageResponse?> listPendingFeedback({ String? cursor, int? limit, String? acceptLanguage, }) async {
    final response = await listPendingFeedbackWithHttpInfo( cursor: cursor, limit: limit, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'PendingFeedbackPageResponse',) as PendingFeedbackPageResponse;
    
    }
    return null;
  }

  /// Submit Horoscope Reaction
  ///
  /// Thumbs up/down on a horoscope (one per horoscope; the last one counts). Engagement only: never used as an accuracy label.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [ReactionIn] reactionIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> submitHoroscopeReactionWithHttpInfo(ReactionIn reactionIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/horoscope/reactions';

    // ignore: prefer_final_locals
    Object? postBody = reactionIn;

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

  /// Submit Horoscope Reaction
  ///
  /// Thumbs up/down on a horoscope (one per horoscope; the last one counts). Engagement only: never used as an accuracy label.
  ///
  /// Parameters:
  ///
  /// * [ReactionIn] reactionIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<ReactionResponse?> submitHoroscopeReaction(ReactionIn reactionIn, { String? acceptLanguage, }) async {
    final response = await submitHoroscopeReactionWithHttpInfo(reactionIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'ReactionResponse',) as ReactionResponse;
    
    }
    return null;
  }

  /// Submit Prediction Feedback
  ///
  /// Did it happen? Allowed once the prediction window has ended (409 ``feedback_not_due`` before); answering again revises it.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] predictionId (required):
  ///   From a horoscope or question answer
  ///
  /// * [FeedbackIn] feedbackIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> submitPredictionFeedbackWithHttpInfo(String predictionId, FeedbackIn feedbackIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/predictions/{prediction_id}/feedback'
      .replaceAll('{prediction_id}', predictionId);

    // ignore: prefer_final_locals
    Object? postBody = feedbackIn;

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

  /// Submit Prediction Feedback
  ///
  /// Did it happen? Allowed once the prediction window has ended (409 ``feedback_not_due`` before); answering again revises it.
  ///
  /// Parameters:
  ///
  /// * [String] predictionId (required):
  ///   From a horoscope or question answer
  ///
  /// * [FeedbackIn] feedbackIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<FeedbackResponse?> submitPredictionFeedback(String predictionId, FeedbackIn feedbackIn, { String? acceptLanguage, }) async {
    final response = await submitPredictionFeedbackWithHttpInfo(predictionId, feedbackIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'FeedbackResponse',) as FeedbackResponse;
    
    }
    return null;
  }
}
