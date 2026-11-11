//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class House {
  /// Returns a new [House] instance.
  House({
    required this.number,
    required this.sign,
    required this.lord,
    required this.start,
    required this.madhya,
    this.occupants = const [],
  });

  /// Minimum value: 1
  /// Maximum value: 12
  int number;

  /// Sign of the house madhya
  ///
  /// Minimum value: 1
  /// Maximum value: 12
  int sign;

  Planet lord;

  num start;

  num madhya;

  List<Planet> occupants;

  @override
  bool operator ==(Object other) => identical(this, other) || other is House &&
    other.number == number &&
    other.sign == sign &&
    other.lord == lord &&
    other.start == start &&
    other.madhya == madhya &&
    _deepEquality.equals(other.occupants, occupants);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (number.hashCode) +
    (sign.hashCode) +
    (lord.hashCode) +
    (start.hashCode) +
    (madhya.hashCode) +
    (occupants.hashCode);

  @override
  String toString() => 'House[number=$number, sign=$sign, lord=$lord, start=$start, madhya=$madhya, occupants=$occupants]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'number'] = this.number;
      json[r'sign'] = this.sign;
      json[r'lord'] = this.lord;
      json[r'start'] = this.start;
      json[r'madhya'] = this.madhya;
      json[r'occupants'] = this.occupants;
    return json;
  }

  /// Returns a new [House] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static House? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "House[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "House[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return House(
        number: mapValueOfType<int>(json, r'number')!,
        sign: mapValueOfType<int>(json, r'sign')!,
        lord: Planet.fromJson(json[r'lord'])!,
        start: num.parse('${json[r'start']}'),
        madhya: num.parse('${json[r'madhya']}'),
        occupants: Planet.listFromJson(json[r'occupants']),
      );
    }
    return null;
  }

  static List<House> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <House>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = House.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, House> mapFromJson(dynamic json) {
    final map = <String, House>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = House.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of House-objects as value to a dart map
  static Map<String, List<House>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<House>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = House.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'number',
    'sign',
    'lord',
    'start',
    'madhya',
    'occupants',
  };
}

