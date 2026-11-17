//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class InterpretationApi {
  InterpretationApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Get Ashtakavarga
  ///
  /// Bhinnashtakavarga (7 planets) and Sarvashtakavarga (total 337).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getAshtakavargaWithHttpInfo(String profileId, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/ashtakavarga'
      .replaceAll('{profile_id}', profileId);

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

  /// Get Ashtakavarga
  ///
  /// Bhinnashtakavarga (7 planets) and Sarvashtakavarga (total 337).
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<AshtakavargaResponse?> getAshtakavarga(String profileId, { String? acceptLanguage, }) async {
    final response = await getAshtakavargaWithHttpInfo(profileId,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'AshtakavargaResponse',) as AshtakavargaResponse;
    
    }
    return null;
  }

  /// Get Doshas
  ///
  /// Dosha checks with cancellations and remedies (remedies are optional traditional suggestions; see the disclaimer).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getDoshasWithHttpInfo(String profileId, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/doshas'
      .replaceAll('{profile_id}', profileId);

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

  /// Get Doshas
  ///
  /// Dosha checks with cancellations and remedies (remedies are optional traditional suggestions; see the disclaimer).
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<DoshaListResponse?> getDoshas(String profileId, { String? acceptLanguage, }) async {
    final response = await getDoshasWithHttpInfo(profileId,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'DoshaListResponse',) as DoshaListResponse;
    
    }
    return null;
  }

  /// Get Findings
  ///
  /// All matched rules with strength, reasons and timing, life-area scores, doshas and remedies, in the response language, with the guidance disclaimer.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getFindingsWithHttpInfo(String profileId, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/findings'
      .replaceAll('{profile_id}', profileId);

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

  /// Get Findings
  ///
  /// All matched rules with strength, reasons and timing, life-area scores, doshas and remedies, in the response language, with the guidance disclaimer.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<FindingsResponse?> getFindings(String profileId, { String? acceptLanguage, }) async {
    final response = await getFindingsWithHttpInfo(profileId,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'FindingsResponse',) as FindingsResponse;
    
    }
    return null;
  }

  /// Get Profile Report
  ///
  /// The birth-chart report: every dosha (present, mild, cancelled or not present, with reasons, notes and optional traditional remedies), yogas grouped by type with the notable ones first, every Sade Sati cycle and Dhaiya period, and the key events of the life (dasha changes, returns, transits and eclipses on natal points). Guidance only; see the disclaimer.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getProfileReportWithHttpInfo(String profileId, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/report'
      .replaceAll('{profile_id}', profileId);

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

  /// Get Profile Report
  ///
  /// The birth-chart report: every dosha (present, mild, cancelled or not present, with reasons, notes and optional traditional remedies), yogas grouped by type with the notable ones first, every Sade Sati cycle and Dhaiya period, and the key events of the life (dasha changes, returns, transits and eclipses on natal points). Guidance only; see the disclaimer.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<BirthReportResponse?> getProfileReport(String profileId, { String? acceptLanguage, }) async {
    final response = await getProfileReportWithHttpInfo(profileId,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'BirthReportResponse',) as BirthReportResponse;
    
    }
    return null;
  }

  /// Get Yogas
  ///
  /// Yogas present (uncancelled) in the chart.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getYogasWithHttpInfo(String profileId, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/profiles/{profile_id}/yogas'
      .replaceAll('{profile_id}', profileId);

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

  /// Get Yogas
  ///
  /// Yogas present (uncancelled) in the chart.
  ///
  /// Parameters:
  ///
  /// * [String] profileId (required):
  ///   Profile id (yours; others answer 404)
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<YogaListResponse?> getYogas(String profileId, { String? acceptLanguage, }) async {
    final response = await getYogasWithHttpInfo(profileId,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'YogaListResponse',) as YogaListResponse;
    
    }
    return null;
  }
}
