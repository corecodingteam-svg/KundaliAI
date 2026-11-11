//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class BirthDetails {
  /// Returns a new [BirthDetails] instance.
  BirthDetails({
    required this.date,
    this.time,
    this.timeAccuracy,
    required this.place,
    this.utcOffset,
  });

  DateTime date;

  /// Local clock time; null when unknown (12:00 is then used)
  String? time;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  BirthTimeAccuracy? timeAccuracy;

  BirthPlace place;

  /// Overrides time-zone rules, e.g. +04:51 for pre-1955 Bombay Time
  String? utcOffset;

  @override
  bool operator ==(Object other) => identical(this, other) || other is BirthDetails &&
    other.date == date &&
    other.time == time &&
    other.timeAccuracy == timeAccuracy &&
    other.place == place &&
    other.utcOffset == utcOffset;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (date.hashCode) +
    (time == null ? 0 : time!.hashCode) +
    (timeAccuracy == null ? 0 : timeAccuracy!.hashCode) +
    (place.hashCode) +
    (utcOffset == null ? 0 : utcOffset!.hashCode);

  @override
  String toString() => 'BirthDetails[date=$date, time=$time, timeAccuracy=$timeAccuracy, place=$place, utcOffset=$utcOffset]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'date'] = _dateFormatter.format(this.date.toUtc());
    if (this.time != null) {
      json[r'time'] = this.time;
    } else {
      json[r'time'] = null;
    }
    if (this.timeAccuracy != null) {
      json[r'time_accuracy'] = this.timeAccuracy;
    } else {
      json[r'time_accuracy'] = null;
    }
      json[r'place'] = this.place;
    if (this.utcOffset != null) {
      json[r'utc_offset'] = this.utcOffset;
    } else {
      json[r'utc_offset'] = null;
    }
    return json;
  }

  /// Returns a new [BirthDetails] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static BirthDetails? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "BirthDetails[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "BirthDetails[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return BirthDetails(
        date: mapDateTime(json, r'date', r'')!,
        time: mapValueOfType<String>(json, r'time'),
        timeAccuracy: BirthTimeAccuracy.fromJson(json[r'time_accuracy']),
        place: BirthPlace.fromJson(json[r'place'])!,
        utcOffset: mapValueOfType<String>(json, r'utc_offset'),
      );
    }
    return null;
  }

  static List<BirthDetails> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <BirthDetails>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = BirthDetails.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, BirthDetails> mapFromJson(dynamic json) {
    final map = <String, BirthDetails>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = BirthDetails.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of BirthDetails-objects as value to a dart map
  static Map<String, List<BirthDetails>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<BirthDetails>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = BirthDetails.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'date',
    'place',
  };
}

