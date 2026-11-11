# kundali_api.model.PlaceResult

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**geonameId** | **int** |  | 
**name** | **String** | Display name in the requested language (English fallback) | 
**matchedName** | **String** | The name or alias the query matched | 
**admin1** | **String** | State / province in the requested language | 
**countryCode** | **String** |  | 
**country** | **String** |  | 
**region** | **String** | GeoNames \"<country>.<admin1>\" code, e.g. IN.36 (Uttar Pradesh) | [optional] 
**latitude** | **num** |  | 
**longitude** | **num** |  | 
**timezone** | **String** | IANA time zone (timezonefinder; GeoNames as fallback) | 
**population** | **int** |  | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


