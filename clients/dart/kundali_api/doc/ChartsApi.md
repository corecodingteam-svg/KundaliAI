# kundali_api.api.ChartsApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**getKundali**](ChartsApi.md#getkundali) | **GET** /v1/profiles/{profile_id}/kundali | Get Kundali
[**getVargaChart**](ChartsApi.md#getvargachart) | **GET** /v1/profiles/{profile_id}/charts/{varga} | Get Varga Chart
[**getVargaChartImage**](ChartsApi.md#getvargachartimage) | **GET** /v1/profiles/{profile_id}/charts/{varga}/image | Get Varga Chart Image


# **getKundali**
> ChartResponse getKundali(profileId, ayanamsa, houseSystem, acceptLanguage)

Get Kundali

Full D1 chart: planets, Lagna, houses, nakshatras, dignity, combustion, aspects.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = ChartsApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final ayanamsa = ; // Ayanamsa | Override profile setting
final houseSystem = ; // HouseSystem | Override profile setting
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getKundali(profileId, ayanamsa, houseSystem, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling ChartsApi->getKundali: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **ayanamsa** | [**Ayanamsa**](.md)| Override profile setting | [optional] 
 **houseSystem** | [**HouseSystem**](.md)| Override profile setting | [optional] 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**ChartResponse**](ChartResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getVargaChart**
> VargaChartResponse getVargaChart(profileId, varga, acceptLanguage)

Get Varga Chart

Any divisional chart (D1-D60).

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = ChartsApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final varga = D9; // String | Division, e.g. D9
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getVargaChart(profileId, varga, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling ChartsApi->getVargaChart: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **varga** | **String**| Division, e.g. D9 | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**VargaChartResponse**](VargaChartResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getVargaChartImage**
> String getVargaChartImage(profileId, varga, style, theme, format, scale, degrees, acceptLanguage)

Get Varga Chart Image

North or South Indian chart image (SVG; PNG at 1x/2x/3x), labels in the request language. Versions are sent as X-Engine-Version etc.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = ChartsApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final varga = D9; // String | Division, e.g. D9
final style = style_example; // String | 
final theme = theme_example; // String | 
final format = format_example; // String | 
final scale = 56; // int | PNG scale (1x, 2x, 3x)
final degrees = true; // bool | Show degrees next to planets
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getVargaChartImage(profileId, varga, style, theme, format, scale, degrees, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling ChartsApi->getVargaChartImage: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **varga** | **String**| Division, e.g. D9 | 
 **style** | **String**|  | [optional] 
 **theme** | **String**|  | [optional] 
 **format** | **String**|  | [optional] 
 **scale** | **int**| PNG scale (1x, 2x, 3x) | [optional] [default to 1]
 **degrees** | **bool**| Show degrees next to planets | [optional] [default to false]
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

**String**

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: image/svg+xml, image/png, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

