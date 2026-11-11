# kundali_api.api.PlacesApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**searchPlaces**](PlacesApi.md#searchplaces) | **GET** /v1/places/search | Search Places


# **searchPlaces**
> PlaceListResponse searchPlaces(q, lang, limit, acceptLanguage)

Search Places

Place autocomplete in English or Hindi (or any indexed language), ranked exact match → prefix → word match → population. ``\"Lucknow, Uttar\"`` filters by state/country prefix. Signed-in callers only; the query is never logged.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = PlacesApi();
final q = q_example; // String | Name or prefix, any script
final lang = lang_example; // String | Display language (default: Accept-Language)
final limit = 56; // int | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.searchPlaces(q, lang, limit, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling PlacesApi->searchPlaces: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **q** | **String**| Name or prefix, any script | 
 **lang** | **String**| Display language (default: Accept-Language) | [optional] 
 **limit** | **int**|  | [optional] [default to 10]
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**PlaceListResponse**](PlaceListResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

