# kundali_api.model.PanchangSettings

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**ayanamsa** | [**Ayanamsa**](Ayanamsa.md) |  | [optional] 
**sunrise** | **String** | upper_limb: upper edge + refraction (almanac); disc_center: centre + refraction; hindu: centre, no refraction | [optional] 
**monthSystem** | **String** | auto: by region (Purnimanta in North Indian states, else Amanta); amanta/purnimanta: user preference, overrides the region | [optional] 
**abhijitWednesdayException** | **bool** | Mark Abhijit muhurat as not auspicious on Wednesdays (Drik) | [optional] [default to true]

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


