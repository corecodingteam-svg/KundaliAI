//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class BirthMoment {
  /// Returns a new [BirthMoment] instance.
  BirthMoment({
    required this.localDatetime,
    required this.tzName,
    required this.utcDatetime,
    required this.utcOffset,
    required this.jdUt,
    required this.dstAmbiguous,
    required this.dstNonexistent,
    required this.historicalOffsetUsed,
    required this.manualOffsetUsed,
    required this.indiaLocalTimeWarning,
    this.alternateUtcDatetime,
  });

  /// Naive local wall-clock time as entered
  String localDatetime;

  String tzName;

  DateTime utcDatetime;

  /// Offset actually applied (local = UTC + offset)
  String utcOffset;

  /// Julian Day in Universal Time (UT1)
  num jdUt;

  /// Local time occurred twice (clocks set back)
  bool dstAmbiguous;

  /// Local time was skipped (clocks set forward)
  bool dstNonexistent;

  /// Offset differs from the zone's modern standard/DST offsets (e.g. 1942 India war time)
  bool historicalOffsetUsed;

  bool manualOffsetUsed;

  /// Indian birth before 1955: records may use Bombay/Calcutta local time or war time
  bool indiaLocalTimeWarning;

  /// Other valid reading of an ambiguous or skipped local time
  DateTime? alternateUtcDatetime;

  @override
  bool operator ==(Object other) => identical(this, other) || other is BirthMoment &&
    other.localDatetime == localDatetime &&
    other.tzName == tzName &&
    other.utcDatetime == utcDatetime &&
    other.utcOffset == utcOffset &&
    other.jdUt == jdUt &&
    other.dstAmbiguous == dstAmbiguous &&
    other.dstNonexistent == dstNonexistent &&
    other.historicalOffsetUsed == historicalOffsetUsed &&
    other.manualOffsetUsed == manualOffsetUsed &&
    other.indiaLocalTimeWarning == indiaLocalTimeWarning &&
    other.alternateUtcDatetime == alternateUtcDatetime;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (localDatetime.hashCode) +
    (tzName.hashCode) +
    (utcDatetime.hashCode) +
    (utcOffset.hashCode) +
    (jdUt.hashCode) +
    (dstAmbiguous.hashCode) +
    (dstNonexistent.hashCode) +
    (historicalOffsetUsed.hashCode) +
    (manualOffsetUsed.hashCode) +
    (indiaLocalTimeWarning.hashCode) +
    (alternateUtcDatetime == null ? 0 : alternateUtcDatetime!.hashCode);

  @override
  String toString() => 'BirthMoment[localDatetime=$localDatetime, tzName=$tzName, utcDatetime=$utcDatetime, utcOffset=$utcOffset, jdUt=$jdUt, dstAmbiguous=$dstAmbiguous, dstNonexistent=$dstNonexistent, historicalOffsetUsed=$historicalOffsetUsed, manualOffsetUsed=$manualOffsetUsed, indiaLocalTimeWarning=$indiaLocalTimeWarning, alternateUtcDatetime=$alternateUtcDatetime]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'local_datetime'] = this.localDatetime;
      json[r'tz_name'] = this.tzName;
      json[r'utc_datetime'] = this.utcDatetime.toUtc().toIso8601String();
      json[r'utc_offset'] = this.utcOffset;
      json[r'jd_ut'] = this.jdUt;
      json[r'dst_ambiguous'] = this.dstAmbiguous;
      json[r'dst_nonexistent'] = this.dstNonexistent;
      json[r'historical_offset_used'] = this.historicalOffsetUsed;
      json[r'manual_offset_used'] = this.manualOffsetUsed;
      json[r'india_local_time_warning'] = this.indiaLocalTimeWarning;
    if (this.alternateUtcDatetime != null) {
      json[r'alternate_utc_datetime'] = this.alternateUtcDatetime!.toUtc().toIso8601String();
    } else {
      json[r'alternate_utc_datetime'] = null;
    }
    return json;
  }

  /// Returns a new [BirthMoment] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static BirthMoment? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "BirthMoment[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "BirthMoment[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return BirthMoment(
        localDatetime: mapValueOfType<String>(json, r'local_datetime')!,
        tzName: mapValueOfType<String>(json, r'tz_name')!,
        utcDatetime: mapDateTime(json, r'utc_datetime', r'')!,
        utcOffset: mapValueOfType<String>(json, r'utc_offset')!,
        jdUt: num.parse('${json[r'jd_ut']}'),
        dstAmbiguous: mapValueOfType<bool>(json, r'dst_ambiguous')!,
        dstNonexistent: mapValueOfType<bool>(json, r'dst_nonexistent')!,
        historicalOffsetUsed: mapValueOfType<bool>(json, r'historical_offset_used')!,
        manualOffsetUsed: mapValueOfType<bool>(json, r'manual_offset_used')!,
        indiaLocalTimeWarning: mapValueOfType<bool>(json, r'india_local_time_warning')!,
        alternateUtcDatetime: mapDateTime(json, r'alternate_utc_datetime', r''),
      );
    }
    return null;
  }

  static List<BirthMoment> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <BirthMoment>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = BirthMoment.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, BirthMoment> mapFromJson(dynamic json) {
    final map = <String, BirthMoment>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = BirthMoment.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of BirthMoment-objects as value to a dart map
  static Map<String, List<BirthMoment>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<BirthMoment>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = BirthMoment.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'local_datetime',
    'tz_name',
    'utc_datetime',
    'utc_offset',
    'jd_ut',
    'dst_ambiguous',
    'dst_nonexistent',
    'historical_offset_used',
    'manual_offset_used',
    'india_local_time_warning',
  };
}

