# kundali_api.api.DashaApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**getCurrentDasha**](DashaApi.md#getcurrentdasha) | **GET** /v1/profiles/{profile_id}/dasha/current | Get Current Dasha
[**getDashaTimeline**](DashaApi.md#getdashatimeline) | **GET** /v1/profiles/{profile_id}/dasha | Get Dasha Timeline


# **getCurrentDasha**
> CurrentDashaResponse getCurrentDasha(profileId, date, system, levels, acceptLanguage)

Get Current Dasha

Active Maha … Prana periods at a date.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = DashaApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final date = 2013-10-20T19:20:30+01:00; // DateTime | Default: now
final system = ; // DashaSystem | vimshottari or yogini
final levels = 56; // int | Yogini: max 2
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getCurrentDasha(profileId, date, system, levels, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling DashaApi->getCurrentDasha: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **date** | **DateTime**| Default: now | [optional] 
 **system** | [**DashaSystem**](.md)| vimshottari or yogini | [optional] 
 **levels** | **int**| Yogini: max 2 | [optional] [default to 5]
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**CurrentDashaResponse**](CurrentDashaResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getDashaTimeline**
> DashaTimelineResponse getDashaTimeline(profileId, system, levels, from, to, cursor, limit, acceptLanguage)

Get Dasha Timeline

Dasha periods (depth-first: each period before its sub-periods) overlapping [from, to), paginated.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = DashaApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final system = ; // DashaSystem | vimshottari or yogini
final levels = 56; // int | Yogini: max 2
final from = 2013-10-20T19:20:30+01:00; // DateTime | Default: birth
final to = 2013-10-20T19:20:30+01:00; // DateTime | Default: birth + 120 years
final cursor = cursor_example; // String | next_cursor from the previous page
final limit = 56; // int | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getDashaTimeline(profileId, system, levels, from, to, cursor, limit, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling DashaApi->getDashaTimeline: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **system** | [**DashaSystem**](.md)| vimshottari or yogini | [optional] 
 **levels** | **int**| Yogini: max 2 | [optional] [default to 2]
 **from** | **DateTime**| Default: birth | [optional] 
 **to** | **DateTime**| Default: birth + 120 years | [optional] 
 **cursor** | **String**| next_cursor from the previous page | [optional] 
 **limit** | **int**|  | [optional] [default to 200]
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**DashaTimelineResponse**](DashaTimelineResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

