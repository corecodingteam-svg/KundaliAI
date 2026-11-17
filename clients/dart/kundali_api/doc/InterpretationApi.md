# kundali_api.api.InterpretationApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**getAshtakavarga**](InterpretationApi.md#getashtakavarga) | **GET** /v1/profiles/{profile_id}/ashtakavarga | Get Ashtakavarga
[**getDoshas**](InterpretationApi.md#getdoshas) | **GET** /v1/profiles/{profile_id}/doshas | Get Doshas
[**getFindings**](InterpretationApi.md#getfindings) | **GET** /v1/profiles/{profile_id}/findings | Get Findings
[**getProfileReport**](InterpretationApi.md#getprofilereport) | **GET** /v1/profiles/{profile_id}/report | Get Profile Report
[**getYogas**](InterpretationApi.md#getyogas) | **GET** /v1/profiles/{profile_id}/yogas | Get Yogas


# **getAshtakavarga**
> AshtakavargaResponse getAshtakavarga(profileId, acceptLanguage)

Get Ashtakavarga

Bhinnashtakavarga (7 planets) and Sarvashtakavarga (total 337).

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = InterpretationApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getAshtakavarga(profileId, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling InterpretationApi->getAshtakavarga: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**AshtakavargaResponse**](AshtakavargaResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getDoshas**
> DoshaListResponse getDoshas(profileId, acceptLanguage)

Get Doshas

Dosha checks with cancellations and remedies (remedies are optional traditional suggestions; see the disclaimer).

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = InterpretationApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getDoshas(profileId, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling InterpretationApi->getDoshas: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**DoshaListResponse**](DoshaListResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getFindings**
> FindingsResponse getFindings(profileId, acceptLanguage)

Get Findings

All matched rules with strength, reasons and timing, life-area scores, doshas and remedies, in the response language, with the guidance disclaimer.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = InterpretationApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getFindings(profileId, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling InterpretationApi->getFindings: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**FindingsResponse**](FindingsResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getProfileReport**
> BirthReportResponse getProfileReport(profileId, acceptLanguage)

Get Profile Report

The birth-chart report: every dosha (present, mild, cancelled or not present, with reasons, notes and optional traditional remedies), yogas grouped by type with the notable ones first, every Sade Sati cycle and Dhaiya period, and the key events of the life (dasha changes, returns, transits and eclipses on natal points). Guidance only; see the disclaimer.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = InterpretationApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getProfileReport(profileId, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling InterpretationApi->getProfileReport: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**BirthReportResponse**](BirthReportResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getYogas**
> YogaListResponse getYogas(profileId, acceptLanguage)

Get Yogas

Yogas present (uncancelled) in the chart.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = InterpretationApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getYogas(profileId, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling InterpretationApi->getYogas: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**YogaListResponse**](YogaListResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

