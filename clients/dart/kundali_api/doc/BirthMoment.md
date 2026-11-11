# kundali_api.model.BirthMoment

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**localDatetime** | **String** | Naive local wall-clock time as entered | 
**tzName** | **String** |  | 
**utcDatetime** | [**DateTime**](DateTime.md) |  | 
**utcOffset** | **String** | Offset actually applied (local = UTC + offset) | 
**jdUt** | **num** | Julian Day in Universal Time (UT1) | 
**dstAmbiguous** | **bool** | Local time occurred twice (clocks set back) | 
**dstNonexistent** | **bool** | Local time was skipped (clocks set forward) | 
**historicalOffsetUsed** | **bool** | Offset differs from the zone's modern standard/DST offsets (e.g. 1942 India war time) | 
**manualOffsetUsed** | **bool** |  | 
**indiaLocalTimeWarning** | **bool** | Indian birth before 1955: records may use Bombay/Calcutta local time or war time | 
**alternateUtcDatetime** | [**DateTime**](DateTime.md) | Other valid reading of an ambiguous or skipped local time | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


