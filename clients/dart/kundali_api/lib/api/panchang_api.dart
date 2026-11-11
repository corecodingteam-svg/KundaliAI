//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class PanchangApi {
  PanchangApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Get Panchang
  ///
  /// Daily panchang for a place (lat/lng or place_id): tithi, vara, nakshatra, yoga, karana with times, sunrise/sunset, moonrise/moonset, Rahu Kaal, Yamaganda, Gulika, Abhijit and Brahma muhurat. Public. Coordinates are not logged.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [DateTime] date:
  ///   Default: today at the place
  ///
  /// * [num] lat:
  ///
  /// * [num] lng:
  ///
  /// * [int] placeId:
  ///   GeoNames id (from /v1/places/search) instead of lat/lng
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getPanchangWithHttpInfo({ DateTime? date, num? lat, num? lng, int? placeId, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/panchang';

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (date != null) {
      queryParams.addAll(_queryParams('', 'date', date));
    }
    if (lat != null) {
      queryParams.addAll(_queryParams('', 'lat', lat));
    }
    if (lng != null) {
      queryParams.addAll(_queryParams('', 'lng', lng));
    }
    if (placeId != null) {
      queryParams.addAll(_queryParams('', 'place_id', placeId));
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

  /// Get Panchang
  ///
  /// Daily panchang for a place (lat/lng or place_id): tithi, vara, nakshatra, yoga, karana with times, sunrise/sunset, moonrise/moonset, Rahu Kaal, Yamaganda, Gulika, Abhijit and Brahma muhurat. Public. Coordinates are not logged.
  ///
  /// Parameters:
  ///
  /// * [DateTime] date:
  ///   Default: today at the place
  ///
  /// * [num] lat:
  ///
  /// * [num] lng:
  ///
  /// * [int] placeId:
  ///   GeoNames id (from /v1/places/search) instead of lat/lng
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<PanchangResponse?> getPanchang({ DateTime? date, num? lat, num? lng, int? placeId, String? acceptLanguage, }) async {
    final response = await getPanchangWithHttpInfo( date: date, lat: lat, lng: lng, placeId: placeId, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'PanchangResponse',) as PanchangResponse;
    
    }
    return null;
  }
}
