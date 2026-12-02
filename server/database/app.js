const express = require('express');
const mongoose = require('mongoose');
const { randomInt } = require('node:crypto');
const Dealership = require('./dealership');
const Review = require('./review');
const { dealerships } = require('./data/dealerships.json');
const { reviews } = require('./data/reviews.json');

const app = express();
app.use(express.json({ limit: '16kb' }));

app.get('/health', (req, res) => res.json({ status: 'ok' }));
app.get('/fetchDealers', async (req, res) => {
  res.json(await Dealership.find({}, { _id: 0, __v: 0 }).sort({ id: 1 }));
});
app.get('/fetchDealers/:state', async (req, res) => {
  const matches = await Dealership.find({ state: req.params.state }, { _id: 0, __v: 0 })
    .collation({ locale: 'en', strength: 2 }).sort({ id: 1 });
  res.json(matches);
});
app.get('/fetchDealer/:id', async (req, res) => {
  res.json(await Dealership.findOne({ id: Number(req.params.id) }, { _id: 0, __v: 0 }));
});
app.get('/fetchReviews/dealer/:id', async (req, res) => {
  res.json(await Review.find({ dealership: Number(req.params.id) }, { _id: 0, __v: 0 }).sort({ _id: -1 }));
});
app.post('/insert_review', async (req, res) => {
  const review = await Review.create({ ...req.body, id: randomInt(1000000, 2 ** 40) });
  res.status(201).json({ id: review.id });
});
app.use((error, req, res, next) => {
  if (res.headersSent) return next(error);
  console.error(error.message);
  res.status(error.name === 'ValidationError' ? 400 : 500).json({ error: 'Unable to complete the request.' });
});

async function start() {
  await mongoose.connect(process.env.MONGODB_URI || 'mongodb://mongo_db:27017/dealerships');
  await Promise.all([Dealership.init(), Review.init()]);
  await Promise.all([
    Dealership.bulkWrite(dealerships.map(dealer => ({
      updateOne: { filter: { id: dealer.id }, update: { $setOnInsert: dealer }, upsert: true },
    }))),
    Review.bulkWrite(reviews.map(review => ({
      updateOne: { filter: { id: review.id }, update: { $setOnInsert: review }, upsert: true },
    }))),
  ]);
  const port = process.env.PORT || 3030;
  app.listen(port, '0.0.0.0', () => console.log('Dealership API listening on port ' + port));
}

start().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
