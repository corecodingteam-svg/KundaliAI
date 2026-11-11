//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Placement {
  /// Returns a new [Placement] instance.
  Placement({
    required this.longitude,
    required this.sign,
    required this.degreeInSign,
    required this.nakshatra,
    required this.pada,
    required this.nakshatraLord,
    required this.signLord,
    required this.house,
  });

  num longitude;

  /// Minimum value: 1
  /// Maximum value: 12
  int sign;

  num degreeInSign;

  /// Minimum value: 1
  /// Maximum value: 27
  int nakshatra;

  /// Minimum value: 1
  /// Maximum value: 4
  int pada;

  Planet nakshatraLord;

  Planet signLord;

  /// Minimum value: 1
  /// Maximum value: 12
  int house;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Placement &&
    other.longitude == longitude &&
    other.sign == sign &&
    other.degreeInSign == degreeInSign &&
    other.nakshatra == nakshatra &&
    other.pada == pada &&
    other.nakshatraLord == nakshatraLord &&
    other.signLord == signLord &&
    other.house == house;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (longitude.hashCode) +
    (sign.hashCode) +
    (degreeInSign.hashCode) +
    (nakshatra.hashCode) +
    (pada.hashCode) +
    (nakshatraLord.hashCode) +
    (signLord.hashCode) +
    (house.hashCode);

  @override
  String toString() => 'Placement[longitude=$longitude, sign=$sign, degreeInSign=$degreeInSign, nakshatra=$nakshatra, pada=$pada, nakshatraLord=$nakshatraLord, signLord=$signLord, house=$house]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'longitude'] = this.longitude;
      json[r'sign'] = this.sign;
      json[r'degree_in_sign'] = this.degreeInSign;
      json[r'nakshatra'] = this.nakshatra;
      json[r'pada'] = this.pada;
      json[r'nakshatra_lord'] = this.nakshatraLord;
      json[r'sign_lord'] = this.signLord;
      json[r'house'] = this.house;
    return json;
  }

  /// Returns a new [Placement] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Placement? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Placement[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Placement[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Placement(
        longitude: num.parse('${json[r'longitude']}'),
        sign: mapValueOfType<int>(json, r'sign')!,
        degreeInSign: num.parse('${json[r'degree_in_sign']}'),
        nakshatra: mapValueOfType<int>(json, r'nakshatra')!,
        pada: mapValueOfType<int>(json, r'pada')!,
        nakshatraLord: Planet.fromJson(json[r'nakshatra_lord'])!,
        signLord: Planet.fromJson(json[r'sign_lord'])!,
        house: mapValueOfType<int>(json, r'house')!,
      );
    }
    return null;
  }

  static List<Placement> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Placement>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Placement.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Placement> mapFromJson(dynamic json) {
    final map = <String, Placement>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Placement.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Placement-objects as value to a dart map
  static Map<String, List<Placement>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Placement>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Placement.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'longitude',
    'sign',
    'degree_in_sign',
    'nakshatra',
    'pada',
    'nakshatra_lord',
    'sign_lord',
    'house',
  };
}

