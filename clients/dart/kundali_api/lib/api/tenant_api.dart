//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class TenantApi {
  TenantApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Tenant Kundli
  ///
  /// The complete kundli for birth details in one call: D1 chart, all 16 vargas, Vimshottari and Yogini dashas, panchang at birth, transits (Sade Sati / Dhaiya), Ashtakavarga, rule findings with remedies, and the birth report (doshas, yogas, key events). **Nothing is stored.**
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [ChartPreviewIn] chartPreviewIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> tenantKundliWithHttpInfo(ChartPreviewIn chartPreviewIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/tenant/kundli';

    // ignore: prefer_final_locals
    Object? postBody = chartPreviewIn;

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

  /// Tenant Kundli
  ///
  /// The complete kundli for birth details in one call: D1 chart, all 16 vargas, Vimshottari and Yogini dashas, panchang at birth, transits (Sade Sati / Dhaiya), Ashtakavarga, rule findings with remedies, and the birth report (doshas, yogas, key events). **Nothing is stored.**
  ///
  /// Parameters:
  ///
  /// * [ChartPreviewIn] chartPreviewIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<TenantKundliResponse?> tenantKundli(ChartPreviewIn chartPreviewIn, { String? acceptLanguage, }) async {
    final response = await tenantKundliWithHttpInfo(chartPreviewIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'TenantKundliResponse',) as TenantKundliResponse;
    
    }
    return null;
  }

  /// Tenant Kundli Image
  ///
  /// North/South Indian chart image for any varga. **Nothing is stored.**
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [ChartImagePreviewIn] chartImagePreviewIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> tenantKundliImageWithHttpInfo(ChartImagePreviewIn chartImagePreviewIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/tenant/kundli/image';

    // ignore: prefer_final_locals
    Object? postBody = chartImagePreviewIn;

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

  /// Tenant Kundli Image
  ///
  /// North/South Indian chart image for any varga. **Nothing is stored.**
  ///
  /// Parameters:
  ///
  /// * [ChartImagePreviewIn] chartImagePreviewIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<String?> tenantKundliImage(ChartImagePreviewIn chartImagePreviewIn, { String? acceptLanguage, }) async {
    final response = await tenantKundliImageWithHttpInfo(chartImagePreviewIn,  acceptLanguage: acceptLanguage, );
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

  /// Tenant Me
  ///
  /// Which tenant the API key belongs to (a connection check).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> tenantMeWithHttpInfo({ String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/tenant/me';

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

  /// Tenant Me
  ///
  /// Which tenant the API key belongs to (a connection check).
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<TenantMeResponse?> tenantMe({ String? acceptLanguage, }) async {
    final response = await tenantMeWithHttpInfo( acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'TenantMeResponse',) as TenantMeResponse;
    
    }
    return null;
  }
}
