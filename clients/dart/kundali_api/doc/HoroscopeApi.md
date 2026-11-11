# kundali_api.api.HoroscopeApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**getGenericHoroscope**](HoroscopeApi.md#getgenerichoroscope) | **GET** /v1/horoscope/{moon_sign} | Get Generic Horoscope
[**getPersonalHoroscope**](HoroscopeApi.md#getpersonalhoroscope) | **GET** /v1/profiles/{profile_id}/horoscope | Get Personal Horoscope


# **getGenericHoroscope**
> HoroscopeResponse getGenericHoroscope(moonSign, period, date, acceptLanguage)

Get Generic Horoscope

Generic horoscope by Moon sign (Chandra Lagna, transits only). Pre-generated nightly by Celery Beat and served from the cache; computed on demand for other dates. Public and CDN-cacheable until the period ends (ETag for revalidation).

### Example
```dart
import 'package:kundali_api/api.dart';

final api_instance = HoroscopeApi();
final moonSign = sagittarius; // SignKey | Moon sign (rashi)
final period = ; // HoroscopePeriod | 
final date = 2013-10-20; // DateTime | Any date in the period; default today
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getGenericHoroscope(moonSign, period, date, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling HoroscopeApi->getGenericHoroscope: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **moonSign** | [**SignKey**](.md)| Moon sign (rashi) | 
 **period** | [**HoroscopePeriod**](.md)|  | [optional] 
 **date** | **DateTime**| Any date in the period; default today | [optional] 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**HoroscopeResponse**](HoroscopeResponse.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getPersonalHoroscope**
> HoroscopeResponse getPersonalHoroscope(profileId, period, date, acceptLanguage)

Get Personal Horoscope

Personalised horoscope from dasha, transits from Moon and Lagna, Ashtakavarga and active yogas (yearly: Varshphal-lite). Computed on the first request per profile and period, then cached until the period ends; its checkable predictions are stored for later check-ins.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = HoroscopeApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final period = ; // HoroscopePeriod | 
final date = 2013-10-20; // DateTime | Any date in the period; default today
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getPersonalHoroscope(profileId, period, date, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling HoroscopeApi->getPersonalHoroscope: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **period** | [**HoroscopePeriod**](.md)|  | [optional] 
 **date** | **DateTime**| Any date in the period; default today | [optional] 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**HoroscopeResponse**](HoroscopeResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

