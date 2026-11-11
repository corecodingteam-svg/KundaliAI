//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class DashaApi {
  DashaApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Get Current Dasha
  ///
  /// Active Maha … Prana periods at a date.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [DateTime] date:
  ///   Default: now
  ///
  /// * [DashaSystem] system:
  ///   vimshottari or yogini
  ///
  /// * [int] levels:
  ///   Yogini: max 2
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getCurrentDashaWithHttpInfo(String profileId, { DateTime? date, DashaSystem? system, int? levels, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/dasha/current'
      .replaceAll('{profile_id}', profileId);

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (date != null) {
      queryParams.addAll(_queryParams('', 'date', date));
    }
    if (system != null) {
      queryParams.addAll(_queryParams('', 'system', system));
    }
    if (levels != null) {
      queryParams.addAll(_queryParams('', 'levels', levels));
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

  /// Get Current Dasha
  ///
  /// Active Maha … Prana periods at a date.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [DateTime] date:
  ///   Default: now
  ///
  /// * [DashaSystem] system:
  ///   vimshottari or yogini
  ///
  /// * [int] levels:
  ///   Yogini: max 2
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<CurrentDashaResponse?> getCurrentDasha(String profileId, { DateTime? date, DashaSystem? system, int? levels, String? acceptLanguage, }) async {
    final response = await getCurrentDashaWithHttpInfo(profileId,  date: date, system: system, levels: levels, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'CurrentDashaResponse',) as CurrentDashaResponse;
    
    }
    return null;
  }

  /// Get Dasha Timeline
  ///
  /// Dasha periods (depth-first: each period before its sub-periods) overlapping [from, to), paginated.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [DashaSystem] system:
  ///   vimshottari or yogini
  ///
  /// * [int] levels:
  ///   Yogini: max 2
  ///
  /// * [DateTime] from:
  ///   Default: birth
  ///
  /// * [DateTime] to:
  ///   Default: birth + 120 years
  ///
  /// * [String] cursor:
  ///   next_cursor from the previous page
  ///
  /// * [int] limit:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getDashaTimelineWithHttpInfo(String profileId, { DashaSystem? system, int? levels, DateTime? from, DateTime? to, String? cursor, int? limit, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/dasha'
      .replaceAll('{profile_id}', profileId);

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (system != null) {
      queryParams.addAll(_queryParams('', 'system', system));
    }
    if (levels != null) {
      queryParams.addAll(_queryParams('', 'levels', levels));
    }
    if (from != null) {
      queryParams.addAll(_queryParams('', 'from', from));
    }
    if (to != null) {
      queryParams.addAll(_queryParams('', 'to', to));
    }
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

  /// Get Dasha Timeline
  ///
  /// Dasha periods (depth-first: each period before its sub-periods) overlapping [from, to), paginated.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [DashaSystem] system:
  ///   vimshottari or yogini
  ///
  /// * [int] levels:
  ///   Yogini: max 2
  ///
  /// * [DateTime] from:
  ///   Default: birth
  ///
  /// * [DateTime] to:
  ///   Default: birth + 120 years
  ///
  /// * [String] cursor:
  ///   next_cursor from the previous page
  ///
  /// * [int] limit:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<DashaTimelineResponse?> getDashaTimeline(String profileId, { DashaSystem? system, int? levels, DateTime? from, DateTime? to, String? cursor, int? limit, String? acceptLanguage, }) async {
    final response = await getDashaTimelineWithHttpInfo(profileId,  system: system, levels: levels, from: from, to: to, cursor: cursor, limit: limit, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'DashaTimelineResponse',) as DashaTimelineResponse;
    
    }
    return null;
  }
}
