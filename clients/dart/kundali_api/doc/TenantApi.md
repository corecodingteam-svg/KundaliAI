# kundali_api.api.TenantApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**tenantKundli**](TenantApi.md#tenantkundli) | **POST** /v1/tenant/kundli | Tenant Kundli
[**tenantKundliImage**](TenantApi.md#tenantkundliimage) | **POST** /v1/tenant/kundli/image | Tenant Kundli Image
[**tenantMe**](TenantApi.md#tenantme) | **GET** /v1/tenant/me | Tenant Me


# **tenantKundli**
> TenantKundliResponse tenantKundli(chartPreviewIn, acceptLanguage)

Tenant Kundli

The complete kundli for birth details in one call: D1 chart, all 16 vargas, Vimshottari and Yogini dashas, panchang at birth, transits (Sade Sati / Dhaiya), Ashtakavarga, rule findings with remedies, and the birth report (doshas, yogas, key events). **Nothing is stored.**

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: bearer
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('bearer').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('bearer').setAccessToken(yourTokenGeneratorFunction);

final api_instance = TenantApi();
final chartPreviewIn = ChartPreviewIn(); // ChartPreviewIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.tenantKundli(chartPreviewIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling TenantApi->tenantKundli: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **chartPreviewIn** | [**ChartPreviewIn**](ChartPreviewIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**TenantKundliResponse**](TenantKundliResponse.md)

### Authorization

[bearer](../README.md#bearer)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **tenantKundliImage**
> String tenantKundliImage(chartImagePreviewIn, acceptLanguage)

Tenant Kundli Image

North/South Indian chart image for any varga. **Nothing is stored.**

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: bearer
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('bearer').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('bearer').setAccessToken(yourTokenGeneratorFunction);

final api_instance = TenantApi();
final chartImagePreviewIn = ChartImagePreviewIn(); // ChartImagePreviewIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.tenantKundliImage(chartImagePreviewIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling TenantApi->tenantKundliImage: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **chartImagePreviewIn** | [**ChartImagePreviewIn**](ChartImagePreviewIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

**String**

### Authorization

[bearer](../README.md#bearer)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: image/svg+xml, image/png, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **tenantMe**
> TenantMeResponse tenantMe(acceptLanguage)

Tenant Me

Which tenant the API key belongs to (a connection check).

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: bearer
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('bearer').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('bearer').setAccessToken(yourTokenGeneratorFunction);

final api_instance = TenantApi();
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.tenantMe(acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling TenantApi->tenantMe: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**TenantMeResponse**](TenantMeResponse.md)

### Authorization

[bearer](../README.md#bearer)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

