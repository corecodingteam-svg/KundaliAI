//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class EventsApi {
  EventsApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Create Life Event
  ///
  /// Record a life event. Month/year precision: send the first day of the month/year. Rejects future dates, dates before birth and duplicates (409 ``duplicate_event``). Notes are encrypted at rest.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [LifeEventIn] lifeEventIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> createLifeEventWithHttpInfo(String profileId, LifeEventIn lifeEventIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/events'
      .replaceAll('{profile_id}', profileId);

    // ignore: prefer_final_locals
    Object? postBody = lifeEventIn;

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

  /// Create Life Event
  ///
  /// Record a life event. Month/year precision: send the first day of the month/year. Rejects future dates, dates before birth and duplicates (409 ``duplicate_event``). Notes are encrypted at rest.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [LifeEventIn] lifeEventIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<LifeEventResponse?> createLifeEvent(String profileId, LifeEventIn lifeEventIn, { String? acceptLanguage, }) async {
    final response = await createLifeEventWithHttpInfo(profileId, lifeEventIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'LifeEventResponse',) as LifeEventResponse;
    
    }
    return null;
  }

  /// Create Life Event Batch
  ///
  /// Onboarding: 3-5 past events in one request, stored all or nothing.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [LifeEventBatchIn] lifeEventBatchIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> createLifeEventBatchWithHttpInfo(String profileId, LifeEventBatchIn lifeEventBatchIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/events/batch'
      .replaceAll('{profile_id}', profileId);

    // ignore: prefer_final_locals
    Object? postBody = lifeEventBatchIn;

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

  /// Create Life Event Batch
  ///
  /// Onboarding: 3-5 past events in one request, stored all or nothing.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [LifeEventBatchIn] lifeEventBatchIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<LifeEventListResponse?> createLifeEventBatch(String profileId, LifeEventBatchIn lifeEventBatchIn, { String? acceptLanguage, }) async {
    final response = await createLifeEventBatchWithHttpInfo(profileId, lifeEventBatchIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'LifeEventListResponse',) as LifeEventListResponse;
    
    }
    return null;
  }

  /// Delete Life Event
  ///
  /// Delete a life event.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] eventId (required):
  ///   Event id
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> deleteLifeEventWithHttpInfo(String profileId, String eventId, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/events/{event_id}'
      .replaceAll('{profile_id}', profileId)
      .replaceAll('{event_id}', eventId);

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (acceptLanguage != null) {
      headerParams[r'Accept-Language'] = parameterToString(acceptLanguage);
    }

    const contentTypes = <String>[];


    return apiClient.invokeAPI(
      path,
      'DELETE',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Delete Life Event
  ///
  /// Delete a life event.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] eventId (required):
  ///   Event id
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<void> deleteLifeEvent(String profileId, String eventId, { String? acceptLanguage, }) async {
    final response = await deleteLifeEventWithHttpInfo(profileId, eventId,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
  }

  /// List Life Events
  ///
  /// Life events of a profile, by date.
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
  Future<Response> listLifeEventsWithHttpInfo(String profileId, { String? cursor, int? limit, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/events'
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

  /// List Life Events
  ///
  /// Life events of a profile, by date.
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
  Future<LifeEventPageResponse?> listLifeEvents(String profileId, { String? cursor, int? limit, String? acceptLanguage, }) async {
    final response = await listLifeEventsWithHttpInfo(profileId,  cursor: cursor, limit: limit, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'LifeEventPageResponse',) as LifeEventPageResponse;
    
    }
    return null;
  }
}
