# kundali_api.api.PanchangApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**getPanchang**](PanchangApi.md#getpanchang) | **GET** /v1/panchang | Get Panchang


# **getPanchang**
> PanchangResponse getPanchang(date, lat, lng, placeId, acceptLanguage)

Get Panchang

Daily panchang for a place (lat/lng or place_id): tithi, vara, nakshatra, yoga, karana with times, sunrise/sunset, moonrise/moonset, Rahu Kaal, Yamaganda, Gulika, Abhijit and Brahma muhurat. Public. Coordinates are not logged.

### Example
```dart
import 'package:kundali_api/api.dart';

final api_instance = PanchangApi();
final date = 2013-10-20; // DateTime | Default: today at the place
final lat = 8.14; // num | 
final lng = 8.14; // num | 
final placeId = 56; // int | GeoNames id (from /v1/places/search) instead of lat/lng
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getPanchang(date, lat, lng, placeId, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling PanchangApi->getPanchang: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **date** | **DateTime**| Default: today at the place | [optional] 
 **lat** | **num**|  | [optional] 
 **lng** | **num**|  | [optional] 
 **placeId** | **int**| GeoNames id (from /v1/places/search) instead of lat/lng | [optional] 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**PanchangResponse**](PanchangResponse.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

