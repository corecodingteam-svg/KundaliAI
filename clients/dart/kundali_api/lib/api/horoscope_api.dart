//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class HoroscopeApi {
  HoroscopeApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Get Generic Horoscope
  ///
  /// Generic horoscope by Moon sign (Chandra Lagna, transits only). Pre-generated nightly by Celery Beat and served from the cache; computed on demand for other dates. Public and CDN-cacheable until the period ends (ETag for revalidation).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [SignKey] moonSign (required):
  ///   Moon sign (rashi)
  ///
  /// * [HoroscopePeriod] period:
  ///
  /// * [DateTime] date:
  ///   Any date in the period; default today
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getGenericHoroscopeWithHttpInfo(SignKey moonSign, { HoroscopePeriod? period, DateTime? date, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/horoscope/{moon_sign}'
      .replaceAll('{moon_sign}', moonSign.toString());

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (period != null) {
      queryParams.addAll(_queryParams('', 'period', period));
    }
    if (date != null) {
      queryParams.addAll(_queryParams('', 'date', date));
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

  /// Get Generic Horoscope
  ///
  /// Generic horoscope by Moon sign (Chandra Lagna, transits only). Pre-generated nightly by Celery Beat and served from the cache; computed on demand for other dates. Public and CDN-cacheable until the period ends (ETag for revalidation).
  ///
  /// Parameters:
  ///
  /// * [SignKey] moonSign (required):
  ///   Moon sign (rashi)
  ///
  /// * [HoroscopePeriod] period:
  ///
  /// * [DateTime] date:
  ///   Any date in the period; default today
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<HoroscopeResponse?> getGenericHoroscope(SignKey moonSign, { HoroscopePeriod? period, DateTime? date, String? acceptLanguage, }) async {
    final response = await getGenericHoroscopeWithHttpInfo(moonSign,  period: period, date: date, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'HoroscopeResponse',) as HoroscopeResponse;
    
    }
    return null;
  }

  /// Get Personal Horoscope
  ///
  /// Personalised horoscope from dasha, transits from Moon and Lagna, Ashtakavarga and active yogas (yearly: Varshphal-lite). Computed on the first request per profile and period, then cached until the period ends; its checkable predictions are stored for later check-ins.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [HoroscopePeriod] period:
  ///
  /// * [DateTime] date:
  ///   Any date in the period; default today
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getPersonalHoroscopeWithHttpInfo(String profileId, { HoroscopePeriod? period, DateTime? date, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/horoscope'
      .replaceAll('{profile_id}', profileId);

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (period != null) {
      queryParams.addAll(_queryParams('', 'period', period));
    }
    if (date != null) {
      queryParams.addAll(_queryParams('', 'date', date));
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

  /// Get Personal Horoscope
  ///
  /// Personalised horoscope from dasha, transits from Moon and Lagna, Ashtakavarga and active yogas (yearly: Varshphal-lite). Computed on the first request per profile and period, then cached until the period ends; its checkable predictions are stored for later check-ins.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [HoroscopePeriod] period:
  ///
  /// * [DateTime] date:
  ///   Any date in the period; default today
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<HoroscopeResponse?> getPersonalHoroscope(String profileId, { HoroscopePeriod? period, DateTime? date, String? acceptLanguage, }) async {
    final response = await getPersonalHoroscopeWithHttpInfo(profileId,  period: period, date: date, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'HoroscopeResponse',) as HoroscopeResponse;
    
    }
    return null;
  }
}
