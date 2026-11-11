//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class PlacesApi {
  PlacesApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Search Places
  ///
  /// Place autocomplete in English or Hindi (or any indexed language), ranked exact match → prefix → word match → population. ``\"Lucknow, Uttar\"`` filters by state/country prefix. Signed-in callers only; the query is never logged.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] q (required):
  ///   Name or prefix, any script
  ///
  /// * [String] lang:
  ///   Display language (default: Accept-Language)
  ///
  /// * [int] limit:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> searchPlacesWithHttpInfo(String q, { String? lang, int? limit, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/places/search';

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

      queryParams.addAll(_queryParams('', 'q', q));
    if (lang != null) {
      queryParams.addAll(_queryParams('', 'lang', lang));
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

  /// Search Places
  ///
  /// Place autocomplete in English or Hindi (or any indexed language), ranked exact match → prefix → word match → population. ``\"Lucknow, Uttar\"`` filters by state/country prefix. Signed-in callers only; the query is never logged.
  ///
  /// Parameters:
  ///
  /// * [String] q (required):
  ///   Name or prefix, any script
  ///
  /// * [String] lang:
  ///   Display language (default: Accept-Language)
  ///
  /// * [int] limit:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<PlaceListResponse?> searchPlaces(String q, { String? lang, int? limit, String? acceptLanguage, }) async {
    final response = await searchPlacesWithHttpInfo(q,  lang: lang, limit: limit, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'PlaceListResponse',) as PlaceListResponse;
    
    }
    return null;
  }
}
