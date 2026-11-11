//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class ChartsApi {
  ChartsApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Get Kundali
  ///
  /// Full D1 chart: planets, Lagna, houses, nakshatras, dignity, combustion, aspects.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [Ayanamsa] ayanamsa:
  ///   Override profile setting
  ///
  /// * [HouseSystem] houseSystem:
  ///   Override profile setting
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getKundaliWithHttpInfo(String profileId, { Ayanamsa? ayanamsa, HouseSystem? houseSystem, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/kundali'
      .replaceAll('{profile_id}', profileId);

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (ayanamsa != null) {
      queryParams.addAll(_queryParams('', 'ayanamsa', ayanamsa));
    }
    if (houseSystem != null) {
      queryParams.addAll(_queryParams('', 'house_system', houseSystem));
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

  /// Get Kundali
  ///
  /// Full D1 chart: planets, Lagna, houses, nakshatras, dignity, combustion, aspects.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [Ayanamsa] ayanamsa:
  ///   Override profile setting
  ///
  /// * [HouseSystem] houseSystem:
  ///   Override profile setting
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<ChartResponse?> getKundali(String profileId, { Ayanamsa? ayanamsa, HouseSystem? houseSystem, String? acceptLanguage, }) async {
    final response = await getKundaliWithHttpInfo(profileId,  ayanamsa: ayanamsa, houseSystem: houseSystem, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'ChartResponse',) as ChartResponse;
    
    }
    return null;
  }

  /// Get Varga Chart
  ///
  /// Any divisional chart (D1-D60).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] varga (required):
  ///   Division, e.g. D9
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getVargaChartWithHttpInfo(String profileId, String varga, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/charts/{varga}'
      .replaceAll('{profile_id}', profileId)
      .replaceAll('{varga}', varga);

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
      'GET',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Get Varga Chart
  ///
  /// Any divisional chart (D1-D60).
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] varga (required):
  ///   Division, e.g. D9
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<VargaChartResponse?> getVargaChart(String profileId, String varga, { String? acceptLanguage, }) async {
    final response = await getVargaChartWithHttpInfo(profileId, varga,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'VargaChartResponse',) as VargaChartResponse;
    
    }
    return null;
  }

  /// Get Varga Chart Image
  ///
  /// North or South Indian chart image (SVG; PNG at 1x/2x/3x), labels in the request language. Versions are sent as X-Engine-Version etc.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] varga (required):
  ///   Division, e.g. D9
  ///
  /// * [String] style:
  ///
  /// * [String] theme:
  ///
  /// * [String] format:
  ///
  /// * [int] scale:
  ///   PNG scale (1x, 2x, 3x)
  ///
  /// * [bool] degrees:
  ///   Show degrees next to planets
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getVargaChartImageWithHttpInfo(String profileId, String varga, { String? style, String? theme, String? format, int? scale, bool? degrees, String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/charts/{varga}/image'
      .replaceAll('{profile_id}', profileId)
      .replaceAll('{varga}', varga);

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (style != null) {
      queryParams.addAll(_queryParams('', 'style', style));
    }
    if (theme != null) {
      queryParams.addAll(_queryParams('', 'theme', theme));
    }
    if (format != null) {
      queryParams.addAll(_queryParams('', 'format', format));
    }
    if (scale != null) {
      queryParams.addAll(_queryParams('', 'scale', scale));
    }
    if (degrees != null) {
      queryParams.addAll(_queryParams('', 'degrees', degrees));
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

  /// Get Varga Chart Image
  ///
  /// North or South Indian chart image (SVG; PNG at 1x/2x/3x), labels in the request language. Versions are sent as X-Engine-Version etc.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] varga (required):
  ///   Division, e.g. D9
  ///
  /// * [String] style:
  ///
  /// * [String] theme:
  ///
  /// * [String] format:
  ///
  /// * [int] scale:
  ///   PNG scale (1x, 2x, 3x)
  ///
  /// * [bool] degrees:
  ///   Show degrees next to planets
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<String?> getVargaChartImage(String profileId, String varga, { String? style, String? theme, String? format, int? scale, bool? degrees, String? acceptLanguage, }) async {
    final response = await getVargaChartImageWithHttpInfo(profileId, varga,  style: style, theme: theme, format: format, scale: scale, degrees: degrees, acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'String',) as String;
    
    }
    return null;
  }
}
