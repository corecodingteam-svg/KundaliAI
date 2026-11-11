//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class BirthInput {
  /// Returns a new [BirthInput] instance.
  BirthInput({
    required this.localDate,
    required this.localTime,
    required this.tzName,
    required this.latitude,
    required this.longitude,
    this.manualUtcOffset,
    this.accuracy,
  });

  DateTime localDate;

  String localTime;

  /// IANA time zone, e.g. Asia/Kolkata
  String tzName;

  /// Minimum value: -90.0
  /// Maximum value: 90.0
  num latitude;

  /// Minimum value: -180.0
  /// Maximum value: 180.0
  num longitude;

  /// Overrides tzdata, e.g. +04:51 for pre-1955 Bombay Time
  String? manualUtcOffset;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  BirthTimeAccuracy? accuracy;

  @override
  bool operator ==(Object other) => identical(this, other) || other is BirthInput &&
    other.localDate == localDate &&
    other.localTime == localTime &&
    other.tzName == tzName &&
    other.latitude == latitude &&
    other.longitude == longitude &&
    other.manualUtcOffset == manualUtcOffset &&
    other.accuracy == accuracy;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (localDate.hashCode) +
    (localTime.hashCode) +
    (tzName.hashCode) +
    (latitude.hashCode) +
    (longitude.hashCode) +
    (manualUtcOffset == null ? 0 : manualUtcOffset!.hashCode) +
    (accuracy == null ? 0 : accuracy!.hashCode);

  @override
  String toString() => 'BirthInput[localDate=$localDate, localTime=$localTime, tzName=$tzName, latitude=$latitude, longitude=$longitude, manualUtcOffset=$manualUtcOffset, accuracy=$accuracy]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'local_date'] = _dateFormatter.format(this.localDate.toUtc());
      json[r'local_time'] = this.localTime;
      json[r'tz_name'] = this.tzName;
      json[r'latitude'] = this.latitude;
      json[r'longitude'] = this.longitude;
    if (this.manualUtcOffset != null) {
      json[r'manual_utc_offset'] = this.manualUtcOffset;
    } else {
      json[r'manual_utc_offset'] = null;
    }
    if (this.accuracy != null) {
      json[r'accuracy'] = this.accuracy;
    } else {
      json[r'accuracy'] = null;
    }
    return json;
  }

  /// Returns a new [BirthInput] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static BirthInput? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "BirthInput[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "BirthInput[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return BirthInput(
        localDate: mapDateTime(json, r'local_date', r'')!,
        localTime: mapValueOfType<String>(json, r'local_time')!,
        tzName: mapValueOfType<String>(json, r'tz_name')!,
        latitude: num.parse('${json[r'latitude']}'),
        longitude: num.parse('${json[r'longitude']}'),
        manualUtcOffset: mapValueOfType<String>(json, r'manual_utc_offset'),
        accuracy: BirthTimeAccuracy.fromJson(json[r'accuracy']),
      );
    }
    return null;
  }

  static List<BirthInput> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <BirthInput>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = BirthInput.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, BirthInput> mapFromJson(dynamic json) {
    final map = <String, BirthInput>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = BirthInput.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of BirthInput-objects as value to a dart map
  static Map<String, List<BirthInput>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<BirthInput>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = BirthInput.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'local_date',
    'local_time',
    'tz_name',
    'latitude',
    'longitude',
  };
}

