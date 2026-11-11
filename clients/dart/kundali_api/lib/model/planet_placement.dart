//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class PlanetPlacement {
  /// Returns a new [PlanetPlacement] instance.
  PlanetPlacement({
    required this.longitude,
    required this.sign,
    required this.degreeInSign,
    required this.nakshatra,
    required this.pada,
    required this.nakshatraLord,
    required this.signLord,
    required this.house,
    required this.planet,
    required this.latitude,
    required this.speed,
    required this.retrograde,
    required this.dignity,
    required this.combust,
    required this.distanceFromSun,
    this.aspectedSigns = const [],
    this.aspectedPlanets = const [],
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

  Planet planet;

  num latitude;

  num speed;

  bool retrograde;

  /// None for outer planets (and nodes when disabled)
  Dignity? dignity;

  bool combust;

  num? distanceFromSun;

  List<int> aspectedSigns;

  List<Planet> aspectedPlanets;

  @override
  bool operator ==(Object other) => identical(this, other) || other is PlanetPlacement &&
    other.longitude == longitude &&
    other.sign == sign &&
    other.degreeInSign == degreeInSign &&
    other.nakshatra == nakshatra &&
    other.pada == pada &&
    other.nakshatraLord == nakshatraLord &&
    other.signLord == signLord &&
    other.house == house &&
    other.planet == planet &&
    other.latitude == latitude &&
    other.speed == speed &&
    other.retrograde == retrograde &&
    other.dignity == dignity &&
    other.combust == combust &&
    other.distanceFromSun == distanceFromSun &&
    _deepEquality.equals(other.aspectedSigns, aspectedSigns) &&
    _deepEquality.equals(other.aspectedPlanets, aspectedPlanets);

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
    (house.hashCode) +
    (planet.hashCode) +
    (latitude.hashCode) +
    (speed.hashCode) +
    (retrograde.hashCode) +
    (dignity == null ? 0 : dignity!.hashCode) +
    (combust.hashCode) +
    (distanceFromSun == null ? 0 : distanceFromSun!.hashCode) +
    (aspectedSigns.hashCode) +
    (aspectedPlanets.hashCode);

  @override
  String toString() => 'PlanetPlacement[longitude=$longitude, sign=$sign, degreeInSign=$degreeInSign, nakshatra=$nakshatra, pada=$pada, nakshatraLord=$nakshatraLord, signLord=$signLord, house=$house, planet=$planet, latitude=$latitude, speed=$speed, retrograde=$retrograde, dignity=$dignity, combust=$combust, distanceFromSun=$distanceFromSun, aspectedSigns=$aspectedSigns, aspectedPlanets=$aspectedPlanets]';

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
      json[r'planet'] = this.planet;
      json[r'latitude'] = this.latitude;
      json[r'speed'] = this.speed;
      json[r'retrograde'] = this.retrograde;
    if (this.dignity != null) {
      json[r'dignity'] = this.dignity;
    } else {
      json[r'dignity'] = null;
    }
      json[r'combust'] = this.combust;
    if (this.distanceFromSun != null) {
      json[r'distance_from_sun'] = this.distanceFromSun;
    } else {
      json[r'distance_from_sun'] = null;
    }
      json[r'aspected_signs'] = this.aspectedSigns;
      json[r'aspected_planets'] = this.aspectedPlanets;
    return json;
  }

  /// Returns a new [PlanetPlacement] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static PlanetPlacement? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "PlanetPlacement[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "PlanetPlacement[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return PlanetPlacement(
        longitude: num.parse('${json[r'longitude']}'),
        sign: mapValueOfType<int>(json, r'sign')!,
        degreeInSign: num.parse('${json[r'degree_in_sign']}'),
        nakshatra: mapValueOfType<int>(json, r'nakshatra')!,
        pada: mapValueOfType<int>(json, r'pada')!,
        nakshatraLord: Planet.fromJson(json[r'nakshatra_lord'])!,
        signLord: Planet.fromJson(json[r'sign_lord'])!,
        house: mapValueOfType<int>(json, r'house')!,
        planet: Planet.fromJson(json[r'planet'])!,
        latitude: num.parse('${json[r'latitude']}'),
        speed: num.parse('${json[r'speed']}'),
        retrograde: mapValueOfType<bool>(json, r'retrograde')!,
        dignity: Dignity.fromJson(json[r'dignity']),
        combust: mapValueOfType<bool>(json, r'combust')!,
        distanceFromSun: json[r'distance_from_sun'] == null
            ? null
            : num.parse('${json[r'distance_from_sun']}'),
        aspectedSigns: json[r'aspected_signs'] is Iterable
            ? (json[r'aspected_signs'] as Iterable).cast<int>().toList(growable: false)
            : const [],
        aspectedPlanets: Planet.listFromJson(json[r'aspected_planets']),
      );
    }
    return null;
  }

  static List<PlanetPlacement> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PlanetPlacement>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PlanetPlacement.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, PlanetPlacement> mapFromJson(dynamic json) {
    final map = <String, PlanetPlacement>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = PlanetPlacement.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of PlanetPlacement-objects as value to a dart map
  static Map<String, List<PlanetPlacement>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<PlanetPlacement>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = PlanetPlacement.listFromJson(entry.value, growable: growable,);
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
    'planet',
    'latitude',
    'speed',
    'retrograde',
    'dignity',
    'combust',
    'distance_from_sun',
    'aspected_signs',
    'aspected_planets',
  };
}

