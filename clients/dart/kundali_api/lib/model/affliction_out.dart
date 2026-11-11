//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class AfflictionOut {
  /// Returns a new [AfflictionOut] instance.
  AfflictionOut({
    required this.planet,
    required this.planetName,
    required this.degree,
    this.reasons = const [],
  });

  String planet;

  String planetName;

  num degree;

  List<String> reasons;

  @override
  bool operator ==(Object other) => identical(this, other) || other is AfflictionOut &&
    other.planet == planet &&
    other.planetName == planetName &&
    other.degree == degree &&
    _deepEquality.equals(other.reasons, reasons);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (planet.hashCode) +
    (planetName.hashCode) +
    (degree.hashCode) +
    (reasons.hashCode);

  @override
  String toString() => 'AfflictionOut[planet=$planet, planetName=$planetName, degree=$degree, reasons=$reasons]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'planet'] = this.planet;
      json[r'planet_name'] = this.planetName;
      json[r'degree'] = this.degree;
      json[r'reasons'] = this.reasons;
    return json;
  }

  /// Returns a new [AfflictionOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static AfflictionOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "AfflictionOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "AfflictionOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return AfflictionOut(
        planet: mapValueOfType<String>(json, r'planet')!,
        planetName: mapValueOfType<String>(json, r'planet_name')!,
        degree: num.parse('${json[r'degree']}'),
        reasons: json[r'reasons'] is Iterable
            ? (json[r'reasons'] as Iterable).cast<String>().toList(growable: false)
            : const [],
      );
    }
    return null;
  }

  static List<AfflictionOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <AfflictionOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = AfflictionOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, AfflictionOut> mapFromJson(dynamic json) {
    final map = <String, AfflictionOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = AfflictionOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of AfflictionOut-objects as value to a dart map
  static Map<String, List<AfflictionOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<AfflictionOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = AfflictionOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'planet',
    'planet_name',
    'degree',
    'reasons',
  };
}

